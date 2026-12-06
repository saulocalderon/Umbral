# SPDX-License-Identifier: MIT
# Umbral - baixa dados do OpenStreetMap de um retangulo (bbox) em ladrilhos pela API 0.6
# e gera buildings.geojson / roads.geojson / contagem.json.
# Dados resultantes: (c) colaboradores do OpenStreetMap, ODbL 1.0 (os DADOS, nao este codigo).
# Uso: python osm_baixar.py --bbox oeste,sul,leste,norte --out PASTA [--tile 0.005]
# Use com moderacao: a API oficial e para edicao; para areas grandes prefira um extrato .pbf (Geofabrik).
import argparse, json, os, time, urllib.request
import xml.etree.ElementTree as ET

API = "https://api.openstreetmap.org/api/0.6/map?bbox={},{},{},{}"
UA = "Umbral-mapeamento/0.1 (+https://github.com/saulocalderon/Umbral)"

def baixar(bbox, tile, pasta):
    w, s, e, n = bbox
    os.makedirs(os.path.join(pasta, "tiles"), exist_ok=True)
    arqs = []
    y = s
    while y < n:
        x = w
        while x < e:
            fp = os.path.join(pasta, "tiles", "t_%.4f_%.4f.osm" % (x, y))
            if not os.path.exists(fp):
                url = API.format(x, y, min(x + tile, e), min(y + tile, n))
                for t in range(5):
                    try:
                        req = urllib.request.Request(url, headers={"User-Agent": UA})
                        with urllib.request.urlopen(req, timeout=120) as r:
                            data = r.read()
                        with open(fp, "wb") as fh: fh.write(data)
                        break
                    except Exception as ex:
                        print("erro", ex); time.sleep(5 * (t + 1))
                time.sleep(1.5)  # educacao com o servidor
            arqs.append(fp)
            x += tile
        y += tile
    return arqs

def extrair(arqs, pasta):
    nodes, ways = {}, {}
    for fp in arqs:
        if not os.path.exists(fp): continue
        root = ET.parse(fp).getroot()
        for nd in root.iter("node"):
            nodes[nd.get("id")] = (float(nd.get("lon")), float(nd.get("lat")))
        for wy in root.iter("way"):
            ways[wy.get("id")] = ([r.get("ref") for r in wy.iter("nd")], {t.get("k"): t.get("v") for t in wy.iter("tag")})
    bld, rds = [], []
    for wid, (refs, tags) in ways.items():
        coords = [nodes[r] for r in refs if r in nodes]
        if len(coords) < 2: continue
        props = dict(tags); props["osm_id"] = "way/" + wid
        if "building" in tags and len(coords) >= 4 and refs[0] == refs[-1]:
            h = tags.get("height"); lv = tags.get("building:levels")
            try: props["altura_m"] = float(str(h).replace("m", "").strip()) if h else (float(lv) * 3.0 if lv else None)
            except ValueError: props["altura_m"] = None
            bld.append({"type": "Feature", "properties": props, "geometry": {"type": "Polygon", "coordinates": [coords]}})
        elif "highway" in tags:
            rds.append({"type": "Feature", "properties": props, "geometry": {"type": "LineString", "coordinates": coords}})
    for nome, fs in (("buildings", bld), ("roads", rds)):
        with open(os.path.join(pasta, nome + ".geojson"), "w", encoding="utf-8") as fh:
            json.dump({"type": "FeatureCollection", "features": fs}, fh, ensure_ascii=False)
    hs = sorted(f["properties"]["altura_m"] for f in bld if f["properties"].get("altura_m"))
    cont = {"predios": len(bld), "com_altura_ou_andares": len(hs), "altura_mediana_m": hs[len(hs) // 2] if hs else None,
            "altura_max_m": hs[-1] if hs else None, "vias": len(rds),
            "ruas_com_nome": len({f["properties"].get("name") for f in rds if f["properties"].get("name")})}
    with open(os.path.join(pasta, "contagem.json"), "w", encoding="utf-8") as fh:
        json.dump(cont, fh, ensure_ascii=False, indent=1)
    print(cont)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--bbox", required=True, help="oeste,sul,leste,norte em graus (WGS84)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--tile", type=float, default=0.005)
    a = ap.parse_args()
    bbox = [float(v) for v in a.bbox.split(",")]
    extrair(baixar(bbox, a.tile, a.out), a.out)
