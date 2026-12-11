# SPDX-License-Identifier: MIT
# Umbral - inventario de edificacoes de Sao Paulo a partir do WFS do GeoSampa.
# Dados: Prefeitura de Sao Paulo / GeoSampa, licenca CC BY-SA 4.0 (os DADOS, nao este codigo).
# Uso: python geosampa_inventario.py [--out D:\UmbralAssets\mapa-sp] [--page 20000]
# So usa biblioteca padrao + numpy (roda com o Python do Blender).
import argparse, json, os, sys, time, gzip, ssl, urllib.parse, urllib.request
import numpy as np

WFS = "https://wfs.geosampa.prefeitura.sp.gov.br/geoserver/geoportal/wfs"
UA = "Umbral-mapeamento/0.1 (+https://github.com/saulocalderon/Umbral)"

def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)

def get(params, tries=6, timeout=300):
    url = WFS + "?" + urllib.parse.urlencode(params)
    for t in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:
            log("erro", t + 1, e)
            time.sleep(10 * (t + 1))
    raise RuntimeError("falhou: " + url)

def get_layer(name):
    p = {"service": "WFS", "version": "2.0.0", "request": "GetFeature", "typeNames": "geoportal:" + name,
         "outputFormat": "application/json"}
    return json.loads(get(p))

def rings_of(geom):
    if geom is None: return []
    t = geom["type"]; c = geom["coordinates"]
    if t == "Polygon": return [c]
    if t == "MultiPolygon": return c
    return []

class PolyIndex:
    """Ponto-em-poligono vetorizado (numpy), com caixa envolvente como pre-filtro."""
    def __init__(self, feats, namefn, simplify=None):
        self.items = []
        for f in feats:
            polys = []
            for poly in rings_of(f.get("geometry")):
                rs = []
                for ring in poly:
                    a = np.asarray(ring, dtype=np.float64)[:, :2]
                    if simplify and len(a) > simplify:
                        step = int(np.ceil(len(a) / simplify)); a = np.vstack([a[::step], a[:1]])
                    rs.append(a)
                if rs: polys.append(rs)
            if not polys: continue
            allp = np.vstack([r for p in polys for r in p])
            self.items.append((namefn(f), polys, allp[:, 0].min(), allp[:, 1].min(), allp[:, 0].max(), allp[:, 1].max(), f))
    @staticmethod
    def _inring(x, y, r):
        inside = np.zeros(len(x), dtype=bool)
        x1, y1 = r[:-1, 0], r[:-1, 1]; x2, y2 = r[1:, 0], r[1:, 1]
        for i in range(0, len(x1), 256):
            a1 = x1[i:i+256][None, :]; b1 = y1[i:i+256][None, :]; a2 = x2[i:i+256][None, :]; b2 = y2[i:i+256][None, :]
            yy = y[:, None]; xx = x[:, None]
            cond = (b1 > yy) != (b2 > yy)
            with np.errstate(divide="ignore", invalid="ignore"):
                xin = (a2 - a1) * (yy - b1) / (b2 - b1) + a1
            inside ^= np.logical_xor.reduce(cond & (xx < xin), axis=1)
        return inside
    def assign(self, x, y):
        out = np.full(len(x), -1, dtype=np.int64)
        for k, (nm, polys, x0, y0, x1, y1, f) in enumerate(self.items):
            m = (out < 0) & (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
            idx = np.nonzero(m)[0]
            if len(idx) == 0: continue
            px, py = x[idx], y[idx]
            hit = np.zeros(len(idx), dtype=bool)
            for rs in polys:
                ins = self._inring(px, py, rs[0])
                for h in rs[1:]:
                    ins &= ~self._inring(px, py, h)
                hit |= ins
            out[idx[hit]] = k
        return out

def ring_area_centroid(ring):
    a = np.asarray(ring, dtype=np.float64)[:, :2]
    o = a[0].copy(); a = a - o   # origem local: com UTM (y ~ 7,4e6) o produto cruzado perde precisao e o centroide erra dezenas de metros
    x, y = a[:, 0], a[:, 1]
    cr = x[:-1] * y[1:] - x[1:] * y[:-1]
    A = cr.sum() / 2.0
    if abs(A) < 1e-9:
        return 0.0, x.mean() + o[0], y.mean() + o[1]
    cx = ((x[:-1] + x[1:]) * cr).sum() / (6 * A); cy = ((y[:-1] + y[1:]) * cr).sum() / (6 * A)
    return abs(A), cx + o[0], cy + o[1]

def pick_name(props):
    if isinstance(props, dict) and "properties" in props: props = props["properties"] or {}
    for k in ("nm_subprefeitura", "nm_distrito_municipal", "nm_favela", "nm_nucleo", "nome", "nm_"):
        for kk, v in props.items():
            if kk == k or (k == "nm_" and kk.startswith("nm_")):
                if v: return str(v)
    for kk, v in props.items():
        if isinstance(v, str) and v: return v
    return "?"

def slug(s):
    import unicodedata, re
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "x"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=r"D:\UmbralAssets\mapa-sp")
    ap.add_argument("--page", type=int, default=20000)
    ap.add_argument("--max-pages", type=int, default=0)
    ap.add_argument("--stats-only", action="store_true")
    a = ap.parse_args()
    out = a.out; os.makedirs(out, exist_ok=True)
    bdir = os.path.join(out, "limites"); os.makedirs(bdir, exist_ok=True)
    edir = os.path.join(out, "geosampa", "edificacoes"); os.makedirs(edir, exist_ok=True)

    layers = {}
    for nm in ("subprefeitura", "distrito_municipal", "habita2geosampa_habi_favela2geosampa"):
        fp = os.path.join(bdir, nm + ".geojson")
        if not os.path.exists(fp):
            log("baixando camada", nm)
            d = get_layer(nm)
            with open(fp, "w", encoding="utf-8") as fh: json.dump(d, fh, ensure_ascii=False)
        with open(fp, encoding="utf-8") as fh: layers[nm] = json.load(fh)
        log(nm, len(layers[nm]["features"]), "feicoes; campos:", list(layers[nm]["features"][0]["properties"].keys())[:12])

    subs = PolyIndex(layers["subprefeitura"]["features"], pick_name, simplify=800)
    dists = PolyIndex(layers["distrito_municipal"]["features"], pick_name, simplify=800)
    favs = PolyIndex(layers["habita2geosampa_habi_favela2geosampa"]["features"], pick_name)
    subnames = [it[0] for it in subs.items]; distnames = [it[0] for it in dists.items]
    log("subprefeituras:", len(subnames), "distritos:", len(distnames), "favelas:", len(favs.items))

    state_fp = os.path.join(out, "geosampa", "estado.json")
    state = {"last_id": -1, "done": False, "n": 0}
    if os.path.exists(state_fp):
        with open(state_fp, encoding="utf-8") as fh: state = json.load(fh)

    pages = 0
    while not state["done"] and not a.stats_only:
        p = {"service": "WFS", "version": "2.0.0", "request": "GetFeature", "typeNames": "geoportal:edificacao",
             "outputFormat": "application/json", "count": str(a.page), "sortBy": "cd_identificador",
             "propertyName": "cd_identificador,qt_area_projecao_beiral,qt_altura_edificacao,ge_poligono,tx_escala,sg_fonte_original,dt_criacao",
             "CQL_FILTER": "cd_identificador > %s" % state["last_id"]}
        t0 = time.time()
        d = json.loads(get(p))
        feats = d.get("features", [])
        if not feats:
            state["done"] = True; break
        n = len(feats)
        cx = np.zeros(n); cy = np.zeros(n); ar = np.zeros(n)
        for i, f in enumerate(feats):
            rs = rings_of(f.get("geometry"))
            if rs:
                A, x, y = ring_area_centroid(rs[0][0]); cx[i] = x; cy[i] = y; ar[i] = A
        si = subs.assign(cx, cy); di = dists.assign(cx, cy); fi = favs.assign(cx, cy)
        buckets = {}
        for i, f in enumerate(feats):
            pr = f["properties"]
            sub = subnames[si[i]] if si[i] >= 0 else "fora"
            rec = {"type": "Feature", "geometry": f.get("geometry"), "properties": {
                "id": pr.get("cd_identificador"), "altura_m": pr.get("qt_altura_edificacao"),
                "area_beiral_m2": pr.get("qt_area_projecao_beiral"), "escala": pr.get("tx_escala"),
                "fonte": pr.get("sg_fonte_original"), "dt_criacao": pr.get("dt_criacao"),
                "subprefeitura": sub, "distrito": distnames[di[i]] if di[i] >= 0 else None,
                "favela": favs.items[fi[i]][0] if fi[i] >= 0 else None,
                "cx": round(float(cx[i]), 2), "cy": round(float(cy[i]), 2), "area_m2": round(float(ar[i]), 2)}}
            buckets.setdefault(sub, []).append(json.dumps(rec, ensure_ascii=False, separators=(",", ":")))
        for sub, lines in buckets.items():
            with gzip.open(os.path.join(edir, slug(sub) + ".geojsonl.gz"), "at", encoding="utf-8") as fh:
                fh.write("\n".join(lines) + "\n")
        state["last_id"] = max(float(f["properties"]["cd_identificador"]) for f in feats)
        if state["last_id"] == int(state["last_id"]): state["last_id"] = int(state["last_id"])
        state["n"] += n
        with open(state_fp, "w", encoding="utf-8") as fh: json.dump(state, fh)
        pages += 1
        log("pagina", pages, "n", n, "total", state["n"], "ultimo id", state["last_id"], "%.1fs" % (time.time() - t0))
        if n < a.page: state["done"] = True
        if a.max_pages and pages >= a.max_pages: break
    with open(state_fp, "w", encoding="utf-8") as fh: json.dump(state, fh)
    if state["done"] or a.stats_only:
        stats(out, edir, favs)

def stats(out, edir, favs):
    log("calculando estatisticas")
    res = {}; fav = {}
    for fn in sorted(os.listdir(edir)):
        if not fn.endswith(".geojsonl.gz"): continue
        seen = set(); hs = []; nh = 0; n = 0; area = 0.0; nfav = 0; sub = None; escalas = {}
        with gzip.open(os.path.join(edir, fn), "rt", encoding="utf-8") as fh:
            for line in fh:
                pr = json.loads(line)["properties"]
                if pr["id"] in seen: continue
                seen.add(pr["id"]); n += 1; sub = pr["subprefeitura"]
                area += pr["area_m2"] or 0
                h = pr["altura_m"]
                if h is not None and float(h) > 0: nh += 1; hs.append(float(h))
                e = pr.get("escala") or "?"; escalas[e] = escalas.get(e, 0) + 1
                if pr["favela"]:
                    nfav += 1
                    fv = fav.setdefault(pr["favela"], {"n": 0, "area_edif_m2": 0.0, "subprefeitura": sub})
                    fv["n"] += 1; fv["area_edif_m2"] += pr["area_m2"] or 0
        hs = np.array(hs) if hs else np.array([0.0])
        res[sub] = {"edificacoes": n, "com_altura": nh, "altura_mediana_m": round(float(np.median(hs)), 1),
                    "altura_p90_m": round(float(np.percentile(hs, 90)), 1), "altura_max_m": round(float(hs.max()), 1),
                    "ge_30m": int((hs >= 30).sum()), "ge_50m": int((hs >= 50).sum()), "ge_100m": int((hs >= 100).sum()),
                    "area_projecao_km2": round(area / 1e6, 3), "em_favela": nfav, "escalas": escalas}
        log(sub, res[sub]["edificacoes"])
    # favelas: area do poligono e cobertura
    for nm, polys, *_rest in favs.items:
        A = 0.0
        for rs in polys:
            A += ring_area_centroid(rs[0])[0] - sum(ring_area_centroid(h)[0] for h in rs[1:])
        fv = fav.setdefault(nm, {"n": 0, "area_edif_m2": 0.0, "subprefeitura": None})
        fv["area_poligono_m2"] = fv.get("area_poligono_m2", 0.0) + A
    for nm, fv in fav.items():
        A = fv.get("area_poligono_m2", 0.0)
        fv["edif_por_ha"] = round(fv["n"] / (A / 1e4), 1) if A > 0 else None
        fv["taxa_ocupacao"] = round(fv["area_edif_m2"] / A, 3) if A > 0 else None
    with open(os.path.join(out, "estatisticas-subprefeituras.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(out, "estatisticas-favelas.json"), "w", encoding="utf-8") as fh:
        json.dump(fav, fh, ensure_ascii=False, indent=1)
    log("ok")

if __name__ == "__main__":
    main()
