# SPDX-License-Identifier: MIT
# Umbral - confere alturas do GeoSampa: sinaliza valores suspeitos, compara com as maiores torres conhecidas
# e com as alturas do OSM. NAO altera os dados de origem: grava dois arquivos de sinalizacao.
#  - correcoes-alturas-geosampa.csv  (so dados do GeoSampa + regra de correcao; CC BY-SA 4.0)
#  - conferencia-alturas-osm.csv     (traz alturas do OSM como evidencia; ODbL, manter separado)
# Requer: numpy, shapely>=2, pyproj.   Uso: python alturas_conferir.py --out D:\UmbralAssets\mapa-sp --ref D:\UmbralAssets\mapa-sp\ref-osm --libs D:\UmbralAssets\pylibs
import argparse, csv, gzip, json, os, sys
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--ref", required=True); ap.add_argument("--libs")
a = ap.parse_args()
if a.libs: sys.path.insert(0, a.libs)
import numpy as np
from shapely import STRtree, points
from pyproj import Transformer
to31983 = Transformer.from_crs(4326, 31983, always_xy=True)
edir = os.path.join(a.out, "geosampa", "edificacoes")
ids, hs, ars, xs, ys, subs = [], [], [], [], [], []
for fn in sorted(os.listdir(edir)):
    if not fn.endswith(".geojsonl.gz"): continue
    with gzip.open(os.path.join(edir, fn), "rt", encoding="utf-8") as fh:
        for line in fh:
            p = json.loads(line)["properties"]
            ids.append(p["id"]); hs.append(float(p["altura_m"]) if p["altura_m"] is not None else np.nan)
            ars.append(p["area_m2"] or 0.0); xs.append(p["cx"]); ys.append(p["cy"]); subs.append(p["subprefeitura"])
ids = np.array(ids); hs = np.array(hs); ars = np.array(ars); xs = np.array(xs); ys = np.array(ys); subs = np.array(subs)
print("geosampa:", len(ids), flush=True)
z = np.load(os.path.join(a.ref, "osm_sp.npz")); ox, oy = to31983.transform(z["lon"], z["lat"]); oh = z["h"]; olv = z["lv"]
otree = STRtree(points(ox, oy))
flag = np.zeros(len(ids), dtype=object)
flag[:] = ""
flag[(hs > 180) & (hs <= 300)] = "ACIMA_180m"
flag[(hs >= 100) & (ars < 100) & (hs <= 180)] = "FINA_>=100m_area<100m2"
flag[(hs >= 60) & (hs < 100) & (ars < 30)] = "FINA_>=60m_area<30m2"
flag[hs > 300] = "ABSURDA_>300m"
flag[hs < 0] = "NEGATIVA"
sel = np.nonzero(flag != "")[0]
print("sinalizados:", len(sel), flush=True)
tr4326 = Transformer.from_crs(31983, 4326, always_xy=True)
lon, lat = tr4326.transform(xs[sel], ys[sel])
pi, gi = otree.query_nearest(points(xs[sel], ys[sel]), max_distance=40, all_matches=False)
near = {int(p): int(g) for p, g in zip(pi, gi)}
rows_g = [["id", "subprefeitura", "lat", "lon", "altura_geosampa_m", "area_m2", "sinal", "regra_de_correcao", "altura_sugerida_m", "acao"]]
rows_o = [["id_geosampa", "lat", "lon", "altura_geosampa_m", "osm_altura_m", "osm_andares", "dist_osm_m", "leitura"]]
for k, i in enumerate(sel):
    h = hs[i]; f = flag[i]; sug = ""; rule = ""; act = "revisar"
    if h > 1000: sug = round(h / 1000.0, 3); rule = "erro de unidade/virgula: valor / 1000"; act = "corrigir (confirmar)"
    elif f == "ABSURDA_>300m" or f == "ACIMA_180m": rule = "nenhum predio de SP passa de 175 m; verificar guindaste, antena ou erro do LiDAR"; act = "limitar a 175 m ate conferir"; sug = 175.0
    elif f.startswith("FINA"): rule = "estrutura fina (antena/para-raios/caixa): manter como mastro, nao como predio"; act = "classificar como mastro"; sug = round(h, 2)
    rows_g.append([int(ids[i]), subs[i], round(float(lat[k]), 6), round(float(lon[k]), 6), h, ars[i], f, rule, sug, act])
    j = near.get(k)
    if j is not None:
        d = float(np.hypot(ox[j] - xs[i], oy[j] - ys[i]))
        rows_o.append([int(ids[i]), round(float(lat[k]), 6), round(float(lon[k]), 6), h, None if np.isnan(oh[j]) else oh[j], None if np.isnan(olv[j]) else olv[j], round(d, 1), ""])
with open(os.path.join(a.out, "correcoes-alturas-geosampa.csv"), "w", newline="", encoding="utf-8") as fh: csv.writer(fh).writerows(rows_g)
with open(os.path.join(a.out, "conferencia-alturas-osm.csv"), "w", newline="", encoding="utf-8") as fh: csv.writer(fh).writerows(rows_o)
# torres conhecidas: maior altura do GeoSampa em 60 m
gtree = STRtree(points(xs, ys)); out = []
for r in csv.DictReader(open(os.path.join(a.ref, "refs_altas.csv"), encoding="utf-8")):
    x, y = to31983.transform(float(r["lon"]), float(r["lat"]))
    idx = gtree.query(points([x], [y])[0].buffer(60))
    cand = [(hs[i], int(ids[i])) for i in idx if not np.isnan(hs[i])]
    best = max(cand) if cand else (None, None)
    out.append({"nome": r["nome"], "altura_osm": r["altura_osm"], "altura_publica": r["altura_publica_conhecida"], "geosampa_max_60m": best[0], "id_geosampa": best[1]})
json.dump(out, open(os.path.join(a.out, "conferencia-torres.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# global: GeoSampa >= 30 m vs OSM com altura
big = np.nonzero(hs >= 30)[0]; pi, gi = otree.query_nearest(points(xs[big], ys[big]), max_distance=15, all_matches=False)
pairs = [(hs[big[p]], oh[g]) for p, g in zip(pi, gi) if not np.isnan(oh[g])]
if pairs:
    r = np.array([b / a_ for a_, b in pairs]); print("pares GeoSampa>=30m x OSM:", len(pairs), "razao OSM/GeoSampa mediana", round(float(np.median(r)), 2), "p10", round(float(np.percentile(r, 10)), 2), "p90", round(float(np.percentile(r, 90)), 2))
    json.dump({"pares": len(pairs), "razao_mediana": float(np.median(r)), "p10": float(np.percentile(r, 10)), "p90": float(np.percentile(r, 90))}, open(os.path.join(a.out, "conferencia-global.json"), "w", encoding="utf-8"))
print("ok")
