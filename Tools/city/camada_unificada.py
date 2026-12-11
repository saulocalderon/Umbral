# SPDX-License-Identifier: MIT
# Umbral - monta a camada unificada de edificacoes de Sao Paulo, um arquivo por subprefeitura:
#   * GeoSampa (CC BY-SA 4.0) em toda a cidade;
#   * Google Open Buildings v3 (confianca >= 0,70; usado sob a opcao CC BY 4.0) DENTRO dos poligonos de favela (HABISP),
#     descartando o que se sobrepoe a uma edificacao do GeoSampa (o GeoSampa tem prioridade);
#   * alturas: guarda o valor original e grava altura_corrigida_m (erro de virgula, teto de 175 m, mastros) sem editar a fonte;
#   * parametros de preenchimento procedural por favela onde a cobertura ainda e baixa.
# A camada resultante e CC BY-SA 4.0 (o CC BY do Google pode ser incorporado a uma obra CC BY-SA). O OSM (ODbL) NAO entra aqui.
# Requer numpy, shapely>=2, pyproj. Os dados ficam FORA do Git.
# Uso: python camada_unificada.py --geosampa PASTA_edificacoes --google gob_v3_dentro_das_favelas.geojsonl.gz --favelas favelas.geojson \
#        --subpref subprefeitura.geojson --correcoes correcoes-alturas-geosampa.csv --cobertura cobertura-favelas.csv \
#        --temporal favelas_temporal.json --out SAIDA
import argparse, csv, gzip, json, os, re, sys, time, unicodedata
import numpy as np
from shapely import STRtree, points
from shapely.geometry import shape, Polygon, mapping
from pyproj import Transformer
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
ap = argparse.ArgumentParser()
for k in ("geosampa", "google", "favelas", "subpref", "correcoes", "cobertura", "temporal", "out"): ap.add_argument("--" + k, required=True)
ap.add_argument("--conf", type=float, default=0.70); ap.add_argument("--sobreposicao", type=float, default=0.30)
ap.add_argument("--por-domicilio", type=float, default=0.6); ap.add_argument("--ocupacao", type=float, default=0.65)
ap.add_argument("--area-tipica", type=float, default=42.0); ap.add_argument("--altura-padrao", type=float, default=7.5)
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "x"
def R(o, nd=2):
    if isinstance(o, float): return round(o, nd)
    if isinstance(o, (list, tuple)): return [R(x, nd) for x in o]
    return o
# limites
fav = [f for f in json.load(open(a.favelas, encoding="utf-8"))["features"] if f["geometry"]]
FG = []; FP = []
for f in fav:
    g = shape(f["geometry"]); FG.append(g if g.is_valid else g.buffer(0)); FP.append(f["properties"])
sub = json.load(open(a.subpref, encoding="utf-8"))["features"]
SG = [shape(f["geometry"]) for f in sub]; SN = [f["properties"]["nm_subprefeitura"] for f in sub]
stree = STRtree(SG); ftree = STRtree(FG)
# correcoes de altura (so GeoSampa)
corr = {}
for r in csv.DictReader(open(a.correcoes, encoding="utf-8")): corr[int(r["id"])] = r
temporal = json.load(open(a.temporal, encoding="utf-8"))
def h_corrigida(i, h):
    """devolve (altura_corrigida, origem, correcao)"""
    if h is None or h <= 0: return None, "sem_altura", None   # GeoSampa grava 0 onde nao ha altura
    r = corr.get(i)
    if r is None: return h, "geosampa", None
    ac = r["acao"]
    if ac.startswith("corrigir"): return float(r["altura_sugerida_m"]), "corrigida_regra", r["regra_de_correcao"]
    if ac.startswith("limitar"): return min(h, float(r["altura_sugerida_m"])), "corrigida_teto", r["regra_de_correcao"]
    return h, "geosampa", "mastro: " + r["regra_de_correcao"]
# ---------- GeoSampa
writers = {}; counts = {}; fav_geo = {}   # fav_geo[gid] -> lista de geometrias do GeoSampa
def W(name):
    if name not in writers: writers[name] = gzip.open(os.path.join(a.out, slug(name) + ".geojsonl.gz"), "wt", encoding="utf-8")
    return writers[name]
def C(name, key, n=1):
    c = counts.setdefault(name, {"geosampa": 0, "google": 0, "geosampa_favela": 0, "google_favela": 0, "sem_altura": 0, "corrigidas": 0}); c[key] += n
fav_idx_geo = []; fav_geo_names = []
for fn in sorted(os.listdir(a.geosampa)):
    if not fn.endswith(".geojsonl.gz"): continue
    with gzip.open(os.path.join(a.geosampa, fn), "rt", encoding="utf-8") as fh:
        for line in fh:
            ft = json.loads(line); p = ft["properties"]; subn = p["subprefeitura"]
            h = float(p["altura_m"]) if p.get("altura_m") is not None else None
            hc, org, why = h_corrigida(int(p["id"]), h)
            out = {"type": "Feature", "geometry": {"type": ft["geometry"]["type"], "coordinates": R(ft["geometry"]["coordinates"])},
                   "properties": {"id": f"gs{p['id']}", "fonte": "GeoSampa", "licenca": "CC BY-SA 4.0", "subprefeitura": subn, "distrito": p.get("distrito"),
                                  "favela": p.get("favela"), "altura_original_m": h, "altura_corrigida_m": hc, "altura_origem": org, "correcao": why,
                                  "area_m2": p.get("area_m2"), "confianca": None}}
            W(subn).write(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
            C(subn, "geosampa")
            if hc is None: C(subn, "sem_altura")
            if org.startswith("corrigida"): C(subn, "corrigidas")
            if p.get("favela"):
                C(subn, "geosampa_favela"); fav_idx_geo.append(shape(ft["geometry"])); fav_geo_names.append(p["favela"])
    log("geosampa", fn)
gtree = STRtree(fav_idx_geo) if fav_idx_geo else None
# ---------- Google dentro das favelas
t = Transformer.from_crs(4326, 31983, always_xy=True)
def proj(g):
    xs, ys = t.transform(*zip(*g["coordinates"][0])) if g["type"] == "Polygon" else (None, None)
    return Polygon(list(zip(xs, ys)))
fav_stats = {}   # por gid
kept = 0; dropped_low = 0; dropped_overlap = 0
for line in gzip.open(a.google, "rt", encoding="utf-8"):
    ft = json.loads(line); p = ft["properties"]
    if p["confianca"] < a.conf: dropped_low += 1; continue
    if ft["geometry"]["type"] != "Polygon": continue
    g = proj(ft["geometry"])
    if not g.is_valid: g = g.buffer(0)
    cx = g.centroid; gid = p["favela_gid"]
    ov = False
    if gtree is not None:
        for j in gtree.query(g):
            inter = g.intersection(fav_idx_geo[j]).area
            if inter / max(g.area, 1e-6) >= a.sobreposicao or fav_idx_geo[j].contains(cx): ov = True; break
    if ov: dropped_overlap += 1; continue
    si = stree.query(cx, predicate="within"); subn = SN[si[0]] if len(si) else "FORA DO MUNICIPIO"
    tm = temporal.get(str(gid), {}).get("2023"); hm = tm["altura_media_m"] if tm and tm.get("altura_media_m") else None
    out = {"type": "Feature", "geometry": {"type": "Polygon", "coordinates": R([list(g.exterior.coords)])},
           "properties": {"id": f"go{gid}_{kept}", "fonte": "Google Open Buildings v3", "licenca": "CC BY 4.0", "subprefeitura": subn, "distrito": None,
                          "favela": p["favela"], "altura_original_m": None, "altura_corrigida_m": hm if hm else a.altura_padrao,
                          "altura_origem": "estimada_2.5D_temporal" if hm else "estimada_padrao", "correcao": None,
                          "area_m2": round(g.area, 1), "confianca": p["confianca"]}}
    W(subn).write(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    C(subn, "google"); C(subn, "google_favela"); kept += 1
    s = fav_stats.setdefault(gid, {"google": 0, "area_google": 0.0}); s["google"] += 1; s["area_google"] += g.area
for w in writers.values(): w.close()
log("google mantidos", kept, "descartados por confianca", dropped_low, "descartados por sobreposicao com GeoSampa", dropped_overlap)
# ---------- cobertura antes/depois e preenchimento procedural, por poligono de favela
geo_by = {}
if gtree is not None:
    pi, gi = ftree.query(points([g.centroid.x for g in fav_idx_geo], [g.centroid.y for g in fav_idx_geo]), predicate="within")
    for p_, g_ in zip(pi, gi):
        s = geo_by.setdefault(g_, {"n": 0, "area": 0.0}); s["n"] += 1; s["area"] += fav_idx_geo[p_].area
rows = []
for k, (g, p) in enumerate(zip(FG, FP)):
    gid = p["gid"]; nome = p.get("nome") or "?"; A = g.area
    try: d = int(float(p.get("tot_domicilio") or 0))
    except Exception: d = 0
    gs = geo_by.get(k, {"n": 0, "area": 0.0}); go = fav_stats.get(gid, {"google": 0, "area_google": 0.0})
    n = gs["n"] + go["google"]; built = gs["area"] + go["area_google"]
    alvo = a.por_domicilio * d; falta_n = max(0, round(alvo - n)); falta_a = max(0.0, a.ocupacao * A - built)
    tm = temporal.get(str(gid), {}).get("2023"); hm = tm["altura_media_m"] if tm and tm.get("altura_media_m") else a.altura_padrao
    precisa = falta_n > 0 and falta_a > a.area_tipica
    rows.append({"gid": gid, "favela": nome, "domicilios": d, "area_m2": round(A, 1), "n_geosampa": gs["n"], "n_google_mantido": go["google"], "n_total_depois": n,
                 "antes_por_domicilio": round(gs["n"] / d, 3) if d else None, "depois_por_domicilio": round(n / d, 3) if d else None,
                 "ocupacao_antes": round(gs["area"] / A, 3), "ocupacao_depois": round(built / A, 3),
                 "preencher": precisa, "construcoes_a_gerar": min(falta_n, round(falta_a / a.area_tipica)) if precisa else 0, "area_a_preencher_m2": round(falta_a, 1) if precisa else 0.0,
                 "area_tipica_m2": a.area_tipica, "altura_media_m": hm, "viela_largura_m": "1-2"})
with open(os.path.join(a.out, "favelas-preenchimento-procedural.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
tot = {"favelas": len(rows), "domicilios": sum(r["domicilios"] for r in rows), "geosampa": sum(r["n_geosampa"] for r in rows), "google_mantido": sum(r["n_google_mantido"] for r in rows),
       "depois": sum(r["n_total_depois"] for r in rows), "favelas_a_preencher": sum(1 for r in rows if r["preencher"]), "construcoes_a_gerar": sum(r["construcoes_a_gerar"] for r in rows),
       "google_descartado_sobreposicao": dropped_overlap, "google_descartado_confianca": dropped_low}
resumo = {"por_subprefeitura": counts, "favelas": tot, "total": {"geosampa": sum(c["geosampa"] for c in counts.values()), "google": sum(c["google"] for c in counts.values())}}
for nm in ("HELIÓPOLIS", "PARAISÓPOLIS"): resumo[nm] = [r for r in rows if r["favela"] == nm]
json.dump(resumo, open(os.path.join(a.out, "resumo-camada-unificada.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(a.out, "ATRIBUICAO.md"), "w", encoding="utf-8").write("""# Atribuição da camada unificada de edificações

Cada feição traz `fonte` e `licenca`.

- **GeoSampa** (`fonte = GeoSampa`): Prefeitura do Município de São Paulo, GeoSampa, edificações (processo SEI 6066.2020/0003044-4), licença **CC BY-SA 4.0**. https://geosampa.prefeitura.sp.gov.br
- **Google Open Buildings v3** (`fonte = Google Open Buildings v3`): Google Research, usado sob a opção **CC BY 4.0**. https://sites.research.google/open-buildings/ . Alturas estimadas vêm do Open Buildings 2.5D Temporal (Sirko et al., arXiv:2310.11622, CC BY 4.0).
- A camada unificada, por incluir dados do GeoSampa, é distribuída sob **CC BY-SA 4.0**. O OpenStreetMap (ODbL) não faz parte desta camada e fica em arquivos separados.
- `altura_original_m` é o valor da fonte; `altura_corrigida_m` aplica as correções documentadas em `docs/mapeamento/PLANO.md`. Nada da fonte foi editado.
- Coordenadas em SIRGAS 2000 / UTM 23S (EPSG:31983), metros.
""")
log("ok", json.dumps(tot, ensure_ascii=False))
