# SPDX-License-Identifier: MIT
# Umbral - compara, por favela (poligonos HABISP/GeoSampa), quantas construcoes cada fonte enxerga:
# GeoSampa (inventario), OSM, Microsoft Building Footprints, Google Open Buildings v3 e Open Buildings 2.5D Temporal.
# Entradas (todas fora do Git):  favelas.geojson (EPSG:31983), estatisticas-favelas.json (inventario GeoSampa),
#   osm_sp.npz (osm_predios.py), gob_sp_v3.csv.gz (google_ob_filtrar.py), ms_*.csv.gz (Microsoft, geojsonl),
#   favelas_temporal.json (favelas_temporal.py)
# Uso: python favelas_contagens.py PASTA_DE_TRABALHO
import sys, os, json, gzip, csv, statistics
import numpy as np, pandas as pd
from shapely import STRtree, points
from shapely.geometry import shape
from shapely import transform as shp_transform
from pyproj import Transformer
os.chdir(sys.argv[1])
fav = json.load(open("favelas.geojson", encoding="utf-8"))["features"]; G = []; ID = []; P = {}
for f in fav:
    if not f["geometry"]: continue
    g = shape(f["geometry"]); g = g if g.is_valid else g.buffer(0); G.append(g); gid = str(f["properties"]["gid"]); ID.append(gid)
    try: dom = int(float(f["properties"].get("tot_domicilio") or 0))
    except Exception: dom = 0
    P[gid] = {"nome": f["properties"].get("nome") or "?", "dom": dom, "area": g.area}
t31983 = Transformer.from_crs(4326, 31983, always_xy=True); t4326 = Transformer.from_crs(31983, 4326, always_xy=True)
tree = STRtree(G)
def contar(x, y, w=None, conf=None):
    pi, gi = tree.query(points(x, y), predicate="within"); n = {i: 0 for i in ID}; n70 = {i: 0 for i in ID}
    for p, g in zip(pi, gi):
        n[ID[g]] += 1
        if conf is not None and conf[p] >= 0.70: n70[ID[g]] += 1
    return n, n70
z = np.load("osm_sp.npz"); ox, oy = t31983.transform(z["lon"], z["lat"]); osm, _ = contar(ox, oy)
df = pd.read_csv("gob_sp_v3.csv.gz", usecols=["lat", "lon", "confidence"]); gx, gy = t31983.transform(df.lon.values, df.lat.values)
gob, gob70 = contar(gx, gy, conf=df.confidence.values)
# Microsoft: centroide de cada poligono (WGS84) -> EPSG:31983
mx = []; my = []; k = 0
while os.path.exists(f"ms_{k}.csv.gz"):
    with gzip.open(f"ms_{k}.csv.gz", "rt", encoding="utf-8") as fh:
        for line in fh:
            c = np.asarray(json.loads(line)["geometry"]["coordinates"][0]); mx.append(c[:, 0].mean()); my.append(c[:, 1].mean())
    k += 1
msx, msy = t31983.transform(np.array(mx), np.array(my)); ms, _ = contar(msx, msy)
gs = json.load(open("estatisticas-favelas.json", encoding="utf-8")); tmp = json.load(open("favelas_temporal.json", encoding="utf-8"))
rows = {}
for gid in ID:
    nm = P[gid]["nome"]; r = rows.setdefault(nm, dict(nome=nm, dom=0, area_m2=0.0, ms=0, osm=0, gob=0, gob70=0, t16=0.0, t23=0.0))
    r["dom"] += P[gid]["dom"]; r["area_m2"] += P[gid]["area"]; r["ms"] += ms[gid]; r["osm"] += osm[gid]; r["gob"] += gob[gid]; r["gob70"] += gob70[gid]
    a = tmp[gid]["2023"]; b = tmp[gid]["2016"]
    if a: r["t23"] += a["contagem_est"]
    if b: r["t16"] += b["contagem_est"]
for nm, r in rows.items(): r["geosampa"] = gs.get(nm, {}).get("n", 0); r["subpref"] = gs.get(nm, {}).get("subprefeitura") or ""
cols = ["nome", "subpref", "dom", "area_m2", "geosampa", "osm", "ms", "gob", "gob70", "t16", "t23"]
with open("cobertura-favelas.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["favela", "subprefeitura", "domicilios_habisp", "area_m2", "n_geosampa", "n_osm", "n_microsoft", "n_google_ob", "n_google_ob_conf70", "est_temporal_2016", "est_temporal_2023"])
    for r in sorted(rows.values(), key=lambda r: -r["dom"]): w.writerow([round(r[c], 1) if isinstance(r[c], float) else r[c] for c in cols])
D = sum(r["dom"] for r in rows.values()); res = {"favelas": len(rows), "domicilios": D}
for k in ["geosampa", "osm", "ms", "gob", "gob70", "t16", "t23"]: res[k] = round(sum(r[k] for r in rows.values()))
big = [r for r in rows.values() if r["dom"] >= 50]; res["favelas_50dom"] = len(big)
for k in ["geosampa", "osm", "ms", "gob", "t23"]:
    res["mediana_por_domicilio_" + k] = round(statistics.median(r[k] / r["dom"] for r in big), 3)
    res["abaixo_10pct_" + k] = sum(1 for r in big if r[k] / r["dom"] < 0.1)
    res["favelas_com_zero_" + k] = sum(1 for r in rows.values() if r[k] == 0)
json.dump(res, open("cobertura-favelas-resumo.json", "w", encoding="utf-8"), indent=1); print(json.dumps(res, indent=1))
