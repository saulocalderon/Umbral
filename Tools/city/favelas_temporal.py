# SPDX-License-Identifier: MIT
# Umbral - estima construcoes dentro de cada favela (HABISP) com o Google Open Buildings 2.5D Temporal
# (Sentinel-2, 2016-2023; CC BY 4.0 ou ODbL). Le so as janelas necessarias dos GeoTIFFs na nuvem.
# Uso: python favelas_temporal.py favelas.geojson temporal_tiles.json saida.json [anos...]
import json, sys, time, math
import numpy as np, rasterio
from rasterio.windows import Window
from rasterio.features import geometry_mask
from rasterio.transform import Affine
from shapely.geometry import shape, box
from concurrent.futures import ThreadPoolExecutor

fav = json.load(open(sys.argv[1], encoding="utf-8"))["features"]; tiles = json.load(open(sys.argv[2], encoding="utf-8")); out = sys.argv[3]
years = sys.argv[4:] or ["2016", "2023"]
W = 12500.0
def vsi(u): return "/vsicurl/" + u.replace("gs://", "https://storage.googleapis.com/")

def one(args):
    gid, name, geom, yr = args
    minx, miny, maxx, maxy = geom.bounds
    gx0 = math.floor(minx * 2) / 2.0; gy1 = math.ceil(maxy * 2) / 2.0
    gw = int(math.ceil((maxx - gx0) * 2)) + 1; gh = int(math.ceil((gy1 - miny) * 2)) + 1
    mosaic = np.full((3, gh, gw), -99.0, dtype=np.float32)
    cand = [(u, X, Y) for u, X, Y in tiles[yr] if box(X, Y - W, X + W, Y).intersects(geom)]
    for u, X, Y in cand:
        # pixels do mosaico que caem dentro do tile
        c0 = max(0, int(round((gx0 - X) / 0.5))); r0 = max(0, int(round((Y - gy1) / 0.5)))
        c1 = min(25000, int(round((gx0 - X) / 0.5)) + gw); r1 = min(25000, int(round((Y - gy1) / 0.5)) + gh)
        if c1 <= c0 or r1 <= r0: continue
        a = None
        for t in range(4):
            try:
                with rasterio.open(vsi(u)) as r:
                    a = r.read(window=Window(c0, r0, c1 - c0, r1 - r0)); break
            except Exception as e:
                time.sleep(2 * (t + 1))
        if a is None: return gid, None
        mc = c0 - int(round((gx0 - X) / 0.5)); mr = r0 - int(round((Y - gy1) / 0.5))
        sub = mosaic[:, mr:mr + a.shape[1], mc:mc + a.shape[2]]
        take = (sub[0] == -99) & (a[0] != -99)
        for b_ in range(3): sub[b_][take] = a[b_][take]
    tr = Affine(0.5, 0, gx0, 0, -0.5, gy1)
    m = geometry_mask([geom], out_shape=(gh, gw), transform=tr, invert=True)
    ok = m & (mosaic[0] != -99)
    cnt = float(mosaic[0][ok].sum()); area_ok = ok.sum() * 0.25
    pm = ok & (mosaic[2] > 0.5); pres = pm.sum() * 0.25
    hm = pm & (mosaic[1] > 0); hn = int(hm.sum()); hsum = float(mosaic[1][hm].sum())
    return gid, {"contagem_est": round(cnt, 1), "area_construida_m2": round(pres, 1), "area_lida_m2": round(area_ok, 1),
                 "altura_media_m": round(hsum / hn, 2) if hn else None}

jobs = []
for f in fav:
    if not f["geometry"]: continue
    g = shape(f["geometry"]); g = g if g.is_valid else g.buffer(0)
    for yr in years: jobs.append((f["properties"]["gid"], f["properties"].get("nome") or "?", g, yr))
res = {}
t0 = time.time(); done = 0
with ThreadPoolExecutor(8) as ex:
    for (gid, r), job in zip(ex.map(one, jobs), jobs):
        res.setdefault(str(gid), {})[job[3]] = r; done += 1
        if done % 100 == 0: print(done, len(jobs), round(time.time() - t0), "s", flush=True)
json.dump(res, open(out, "w", encoding="utf-8"), indent=0)
print("ok")
