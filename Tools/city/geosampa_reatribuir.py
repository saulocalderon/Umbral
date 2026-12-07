# SPDX-License-Identifier: MIT
# Umbral - reatribui as edificacoes do GeoSampa a subprefeitura/distrito/favela usando os limites
# SEM simplificar (shapely), sinaliza alturas suspeitas e regera as estatisticas.
# Dados: PMSP / GeoSampa, CC BY-SA 4.0 (os DADOS, nao este codigo).
# Requer: numpy, shapely>=2, pyproj.
# Uso: python geosampa_reatribuir.py --out D:\UmbralAssets\mapa-sp [--libs D:\UmbralAssets\pylibs]
import argparse, csv, gzip, json, os, re, sys, time, unicodedata
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
ap = argparse.ArgumentParser()
ap.add_argument("--out", default=r"D:\UmbralAssets\mapa-sp"); ap.add_argument("--libs", default=None)
ap.add_argument("--max-dist", type=float, default=100.0,
                help="metros: predios fora de todo limite sao ligados ao limite mais proximo ate esta distancia")
a = ap.parse_args()
if a.libs: sys.path.insert(0, a.libs)
import numpy as np
from shapely import STRtree, points
from shapely.geometry import shape
from pyproj import Transformer

out = a.out; edir = os.path.join(out, "geosampa", "edificacoes"); ndir = os.path.join(out, "geosampa", "edificacoes-novo")
os.makedirs(ndir, exist_ok=True)
def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "x"
def load(name):
    d = json.load(open(os.path.join(out, "limites", name + ".geojson"), encoding="utf-8")); gs, pr = [], []
    for f in d["features"]:
        if not f["geometry"]: continue
        g = shape(f["geometry"]); g = g if g.is_valid else g.buffer(0)
        gs.append(g); pr.append(f["properties"])
    return gs, pr
sg, sp = load("subprefeitura"); dg, dp = load("distrito_municipal"); fg, fp = load("habita2geosampa_habi_favela2geosampa")
snames = [p["nm_subprefeitura"] for p in sp]; dnames = [p["nm_distrito_municipal"] for p in dp]; fnames = [p.get("nome") or "?" for p in fp]
st, dt, ft = STRtree(sg), STRtree(dg), STRtree(fg)
log("limites:", len(sg), len(dg), len(fg))
tr = Transformer.from_crs(31983, 4326, always_xy=True)

def match(tree, pts, n):
    pi, gi = tree.query(pts, predicate="within")
    res = np.full(n, -1, dtype=np.int64)
    o = np.argsort(-gi, kind="stable"); res[pi[o]] = gi[o]
    return res
def nearest(tree, pts, idx, maxd):
    res = np.full(len(idx), -1, dtype=np.int64)
    if len(idx) == 0: return res
    pi, gi = tree.query_nearest(pts[idx], max_distance=maxd, all_matches=False)
    res[pi] = gi
    return res

handles = {}; seen = set(); sub_stats = {}; fav_stats = {}; flags = []; moved = 0; changed = {}
def H(sub):
    if sub not in handles: handles[sub] = gzip.open(os.path.join(ndir, slug(sub) + ".geojsonl.gz"), "wt", encoding="utf-8")
    return handles[sub]
CH = 50000
def centroide(geom):
    # centroide recalculado com origem local (o cx/cy gravado pelas versoes antigas do inventario tinha erro de dezenas de metros no cy)
    c = geom["coordinates"]; ring = c[0][0] if geom["type"] == "MultiPolygon" else c[0]
    a = np.asarray(ring, dtype=np.float64)[:, :2]; o = a[0].copy(); a = a - o; x, y = a[:, 0], a[:, 1]
    cr = x[:-1] * y[1:] - x[1:] * y[:-1]; A = cr.sum() / 2.0
    if abs(A) < 1e-9: return float(x.mean() + o[0]), float(y.mean() + o[1])
    return float(((x[:-1] + x[1:]) * cr).sum() / (6 * A) + o[0]), float(((y[:-1] + y[1:]) * cr).sum() / (6 * A) + o[1])
def process(batch):
    global moved
    for r in batch:
        if r.get("geometry"):
            r["properties"]["cx"], r["properties"]["cy"] = (round(v, 2) for v in centroide(r["geometry"]))
    n = len(batch); cx = np.array([r["properties"]["cx"] for r in batch]); cy = np.array([r["properties"]["cy"] for r in batch])
    pts = points(cx, cy)
    si = match(st, pts, n); di = match(dt, pts, n); fi = match(ft, pts, n)
    out_s = np.nonzero(si < 0)[0]
    near = nearest(st, pts, out_s, a.max_dist)
    pert = np.zeros(n, dtype=bool)
    for k, j in zip(out_s, near):
        if j >= 0: si[k] = j; pert[k] = True
    dn = nearest(dt, pts, np.nonzero(di < 0)[0], a.max_dist)
    for k, j in zip(np.nonzero(di < 0)[0], dn):
        if j >= 0: di[k] = j
    lon, lat = tr.transform(cx, cy)
    for i, r in enumerate(batch):
        p = r["properties"]; old = p.get("subprefeitura")
        sub = snames[si[i]] if si[i] >= 0 else "FORA DO MUNICIPIO"
        if sub != old: moved += 1; changed[(old, sub)] = changed.get((old, sub), 0) + 1
        p["subprefeitura"] = sub; p["distrito"] = dnames[di[i]] if di[i] >= 0 else None
        p["favela"] = fnames[fi[i]] if fi[i] >= 0 else None
        p["limite"] = "proximo" if pert[i] else ("dentro" if si[i] >= 0 else "fora")
        H(sub).write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")
        h = p.get("altura_m"); h = float(h) if h is not None else None; ar = p.get("area_m2") or 0.0
        S = sub_stats.setdefault(sub, {"n": 0, "hs": [], "area": 0.0, "fav": 0, "esc": {}})
        S["n"] += 1; S["area"] += ar
        if h is not None and h > 0: S["hs"].append(h)
        e = p.get("escala") or "?"; S["esc"][e] = S["esc"].get(e, 0) + 1
        if p["favela"]:
            S["fav"] += 1; F = fav_stats.setdefault(p["favela"], {"n": 0, "area_edif_m2": 0.0, "subprefeitura": sub})
            F["n"] += 1; F["area_edif_m2"] += ar
        fl = None
        if h is not None:
            if h > 300: fl = "ABSURDA_>300m"
            elif h > 180: fl = "ACIMA_180m"
            elif h >= 100 and ar < 100: fl = "FINA_>=100m_area<100m2"
            elif h >= 60 and ar < 30: fl = "FINA_>=60m_area<30m2"
            elif h < 0: fl = "NEGATIVA"
        if fl:
            flags.append([p["id"], sub, p["distrito"] or "", round(float(lat[i]), 6), round(float(lon[i]), 6), p["cx"], p["cy"], h, ar, p.get("escala"), p.get("fonte"), fl])

total = 0; batch = []
for fn in sorted(os.listdir(edir)):
    if not fn.endswith(".geojsonl.gz"): continue
    with gzip.open(os.path.join(edir, fn), "rt", encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line); i = r["properties"]["id"]
            if i in seen: continue
            seen.add(i); batch.append(r)
            if len(batch) >= CH: process(batch); total += len(batch); batch = []; log(fn, total)
if batch: process(batch); total += len(batch)
for h in handles.values(): h.close()
log("total", total, "mudaram de subprefeitura:", moved)

res = {}
for sub, S in sub_stats.items():
    hs = np.array(S["hs"]) if S["hs"] else np.array([0.0])
    res[sub] = {"edificacoes": S["n"], "com_altura": len(S["hs"]), "altura_mediana_m": round(float(np.median(hs)), 1),
                "altura_p90_m": round(float(np.percentile(hs, 90)), 1), "altura_max_m": round(float(hs.max()), 1),
                "ge_30m": int((hs >= 30).sum()), "ge_50m": int((hs >= 50).sum()), "ge_100m": int((hs >= 100).sum()),
                "area_projecao_km2": round(S["area"] / 1e6, 3), "em_favela": S["fav"], "escalas": S["esc"]}
areas = {}
for g, nm in zip(fg, fnames): areas[nm] = areas.get(nm, 0.0) + g.area
for nm, A in areas.items():
    F = fav_stats.setdefault(nm, {"n": 0, "area_edif_m2": 0.0, "subprefeitura": None})
    F["area_poligono_m2"] = A
    F["edif_por_ha"] = round(F["n"] / (A / 1e4), 1) if A > 0 else None
    F["taxa_ocupacao"] = round(F["area_edif_m2"] / A, 3) if A > 0 else None
for nm, F in fav_stats.items():
    if F.get("subprefeitura") is None:
        for g, n2, p in zip(fg, fnames, fp):
            if n2 == nm: F["subprefeitura"] = snames[st.query(g.representative_point(), predicate="within")[0]] if len(st.query(g.representative_point(), predicate="within")) else None; break
json.dump(res, open(os.path.join(out, "estatisticas-subprefeituras.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(fav_stats, open(os.path.join(out, "estatisticas-favelas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
with open(os.path.join(out, "alturas-suspeitas-bruto.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["id", "subprefeitura", "distrito", "lat", "lon", "x_31983", "y_31983", "altura_m", "area_m2", "escala", "fonte", "sinal"]); w.writerows(flags)
json.dump({f"{k[0]} -> {k[1]}": v for k, v in sorted(changed.items(), key=lambda kv: -kv[1])}, open(os.path.join(out, "reatribuicao-mudancas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
log("flags:", len(flags), "ok")
