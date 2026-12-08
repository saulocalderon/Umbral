# 1brau - Paulista v3: junta os blocos do OpenStreetMap (ODbL 1.0) do corredor da Av. Paulista em paulista_scene.json.
# Volumes simples (caixas orientadas) com cores solidas, ruas, calcadas, canteiro, parques e arvores.
# Os dados ficam FORA do Git. Uso: python prep_paulista.py --data <pasta-de-dados>
import json, math, re, glob, random, hashlib, os, argparse
_ap = argparse.ArgumentParser(description='Paulista v3: junta os blocos OSM do corredor em paulista_scene.json (volumes simples).')
_ap.add_argument('--data', default=os.environ.get('UMBRAL_PAULISTA_DADOS', 'dados-paulista'), help='pasta com osm-tiles/ e eixo_paulista.json')
_a = _ap.parse_args()
DATA = os.path.abspath(_a.data)
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity
lat0, lon0 = -23.561485942857143, -46.65597354285714
R = 6378137.0
def xy(p): return ((p['lon']-lon0)*math.pi/180*R*math.cos(lat0*math.pi/180), (p['lat']-lat0)*math.pi/180*R)
els = {}
for fn in sorted(glob.glob(os.path.join(DATA, 'osm-tiles', 't*.json'))):
    try: d = json.load(open(fn))['elements']
    except Exception: continue
    for e in d: els[(e['type'], e['id'])] = e
print('elementos unicos', len(els))
def num(s):
    if not s: return None
    v = [float(x.replace(',', '.')) for x in re.findall(r'\d+(?:[.,]\d+)?', s)]
    return max(v) if v else None
def elpoly(e):
    try:
        if e['type'] == 'way':
            pts = [xy(p) for p in e.get('geometry', [])]
            return Polygon(pts) if len(pts) >= 4 else None
        lines = [LineString([xy(p) for p in m['geometry']]) for m in e.get('members', []) if m.get('role') == 'outer' and len(m.get('geometry', [])) > 1]
        polys = list(polygonize(unary_union(lines)))
        return unary_union(polys) if polys else None
    except Exception:
        return None
def rects(poly, maxn=14):
    mrr = poly.minimum_rotated_rectangle
    c = list(mrr.exterior.coords)
    e1 = (c[1][0]-c[0][0], c[1][1]-c[0][1]); e2 = (c[2][0]-c[1][0], c[2][1]-c[1][1])
    ang = math.atan2(e1[1], e1[0])
    if poly.area / max(mrr.area, 1e-6) > 0.82:
        return [(mrr.centroid.x, mrr.centroid.y, math.hypot(*e1), math.hypot(*e2), math.degrees(ang))]
    p = affinity.rotate(poly, -ang, origin=(0, 0), use_radians=True)
    minx, miny, maxx, maxy = p.bounds
    res = max(3.0, (maxy-miny)/maxn)
    out = []; y = miny
    while y < maxy:
        strip = p.intersection(box(minx-1, y, maxx+1, min(y+res, maxy)))
        for g in getattr(strip, 'geoms', [strip]):
            if g.is_empty or g.area < 2: continue
            bx0, by0, bx1, by1 = g.bounds
            w = g.area / max(by1-by0, 0.01); cxr = (bx0+bx1)/2; cyr = (by0+by1)/2
            ca, sa = math.cos(ang), math.sin(ang)
            out.append((cxr*ca-cyr*sa, cxr*sa+cyr*ca, w, by1-by0, math.degrees(ang)))
        y += res
    return out
SKIP_IDS = {1370081491}
LANDMARKS = [('conjunto nacional', 'CN'), ('fiesp', 'FIESP'), ('gazeta', 'GAZETA'), ('casa das rosas', 'ROSAS'), ('itaú cultural', 'ITAU'), ('shopping center 3', 'SC3'),
             ('shopping cidade são paulo', 'SCSP'), ('pietro maria bardi', 'MASP2')]
buildings = []; marks = []; roads = []; parks = []; trees = []
rnd = random.Random(5)
names_seen = {}
for (t, i), e in els.items():
    tg = e.get('tags', {})
    if 'building' in tg and i not in SKIP_IDS and tg.get('building') not in ('roof',):
        g = elpoly(e)
        if g is None or g.is_empty: continue
        if not g.is_valid: g = g.buffer(0)
        h = num(tg.get('height')) or (num(tg.get('building:levels')) or 0) * 3.3 or {'house': 6, 'apartments': 30, 'commercial': 18, 'office': 30, 'retail': 8, 'church': 14, 'hospital': 25, 'university': 15, 'school': 10}.get(tg.get('building'), 12)
        mh = num(tg.get('min_height')) or 0
        if mh >= h - 1: mh = 0
        if str(tg.get('layer', '')).startswith('-'): continue
        nm = tg.get('name', '')
        key = None
        for k, tag in LANDMARKS:
            if k in nm.lower(): key = tag
        col = int(hashlib.md5(str(i).encode()).hexdigest(), 16) % 10
        for pg in getattr(g, 'geoms', [g]):
            if pg.area < 12: continue
            for r in rects(pg):
                buildings.append([round(r[0], 2), round(r[1], 2), round(r[2], 2), round(r[3], 2), round(r[4], 2), round(h, 1), round(mh, 1), col, key or ''])
            if key: marks.append({'name': nm, 'tag': key, 'cx': pg.centroid.x, 'cy': pg.centroid.y, 'h': h, 'area': pg.area})
        if nm: names_seen[nm] = (round(h), round(g.area))
    elif 'highway' in tg:
        hw = tg['highway']
        w = {'trunk': 14, 'primary': 12, 'secondary': 10, 'tertiary': 9, 'residential': 7.5, 'unclassified': 7, 'living_street': 6, 'service': 5}.get(hw, 7)
        pau = tg.get('name') == 'Avenida Paulista'
        if pau: w = 13.5
        else:
            ln = num(tg.get('lanes'))
            if ln: w = max(w, ln * 3.2)
        pts = [xy(p) for p in e.get('geometry', [])]
        for a, b in zip(pts, pts[1:]):
            L = math.hypot(b[0]-a[0], b[1]-a[1])
            if L < 0.5: continue
            roads.append([round((a[0]+b[0])/2, 2), round((a[1]+b[1])/2, 2), round(L+w*0.5, 2), w, round(math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])), 2), 1 if pau else 0, tg.get('name', '')])
    elif tg.get('leisure') in ('park', 'garden'):
        g = elpoly(e)
        if g is None or g.is_empty: continue
        g = g.buffer(0)
        for pg in getattr(g, 'geoms', [g]):
            for r in rects(pg, 10): parks.append([round(v, 2) for v in r])
            dens = 1/110 if 'trianon' in tg.get('name', '').lower() else 1/260
            n = min(int(pg.area * dens), 300); minx, miny, maxx, maxy = pg.bounds; k = 0; tr = 0
            while k < n and tr < 30000:
                tr += 1
                p = Point(rnd.uniform(minx, maxx), rnd.uniform(miny, maxy))
                if pg.contains(p): trees.append([round(p.x, 1), round(p.y, 1), round(rnd.uniform(9, 18), 1), round(rnd.uniform(5, 9), 1)]); k += 1
        if tg.get('name'): names_seen['[parque] ' + tg['name']] = (0, round(g.area))
# centreline of Paulista (media dos dois sentidos)
pl = json.load(open(os.path.join(DATA, 'eixo_paulista.json')))['elements']
pts = [xy(p) for e in pl for p in e['geometry']]
mx = sum(p[0] for p in pts)/len(pts); my = sum(p[1] for p in pts)/len(pts)
import numpy as np
A = np.array([[p[0]-mx, p[1]-my] for p in pts]); u, s_, vt = np.linalg.svd(A, full_matrices=False); ax = vt[0]
if ax[0] < 0: ax = -ax      # eixo aponta de oeste (Consolacao) para leste (Paraiso)
proj = A @ ax
bins = {}
for p, t in zip(pts, proj): bins.setdefault(int(t // 40), []).append(p)
cl = [[round(sum(q[0] for q in v)/len(v), 1), round(sum(q[1] for q in v)/len(v), 1)] for k, v in sorted(bins.items())]
print('centerline pts', len(cl), 'comprimento aprox', round(float(proj.max()-proj.min())), 'm; eixo', ax)
# arvores de calcada na Paulista
cla = np.array(cl)
def nearest(p):
    d = ((cla - np.array(p))**2).sum(1); k = int(d.argmin()); return cla[k], math.sqrt(d[k])
for e in pl:
    gp = [xy(p) for p in e['geometry']]
    for a, b in zip(gp, gp[1:]):
        L = math.hypot(b[0]-a[0], b[1]-a[1]); n = max(1, int(L // 16))
        for k in range(n):
            f = (k+0.5)/n; p = (a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f)
            c, dist = nearest(p)
            if dist < 4: continue
            ox, oy = (p[0]-c[0])/dist, (p[1]-c[1])/dist
            trees.append([round(p[0]+ox*9.0, 1), round(p[1]+oy*9.0, 1), round(rnd.uniform(8, 13), 1), round(rnd.uniform(4.5, 7), 1)])
# canteiro central: distancia media entre as pistas
gaps = []
for p in pts[::5]:
    pass
cla0 = np.array(cl)
def dcl(x, y): return float(np.sqrt(((cla0 - np.array([x, y]))**2).sum(1).min()))
buildings = [b for b in buildings if dcl(b[0], b[1]) < 560]
roads = [r for r in roads if dcl(r[0], r[1]) < 700]
trees = [t for t in trees if dcl(t[0], t[1]) < 600]
parks = [p for p in parks if dcl(p[0], p[1]) < 600]
scene = {'origin': [lat0, lon0], 'b': buildings, 'roads': roads, 'parks': parks, 'trees': trees, 'marks': marks, 'cl': cl}
json.dump(scene, open(os.path.join(DATA, 'paulista_scene.json'), 'w'), separators=(',', ':'))
print('predios(boxes)', len(buildings), 'ruas', len(roads), 'parques(boxes)', len(parks), 'arvores', len(trees), 'landmarks', len(marks))

# ---- vistas (ENU, metros) ao longo da avenida
def cl_idx(x, y):
    d = ((cla - np.array([x, y]))**2).sum(1); return int(d.argmin())
def lm(tag):
    c = [m for m in marks if m['tag'] == tag]
    return max(c, key=lambda m: m['h']*1000 + m['area']) if c else None
views = []
def along(name, i0, i1, z0=11.0, z1=14.0):
    i0 = max(0, min(len(cl)-1, i0)); i1 = max(0, min(len(cl)-1, i1))
    views.append([name, [cl[i0][0], cl[i0][1], z0], [cl[i1][0], cl[i1][1], z1]])
n = len(cl)
along('1_consolacao_augusta', 2, 9)
m = lm('CN'); i = cl_idx(m['cx'], m['cy']) if m else int(n*0.1)
along('2_conjunto_nacional', i-4, i+2, 11, min(40, (m['h']*0.5 if m else 20)))
m = lm('FIESP'); i = cl_idx(m['cx'], m['cy']) if m else int(n*0.55)
along('4_trecho_fiesp_aprox', i-4, i+2, 11, min(40, (m['h']*0.5 if m else 20)))
m = lm('GAZETA'); i = cl_idx(m['cx'], m['cy']) if m else int(n*0.68)
along('5_gazeta', i-4, i+2, 11, min(40, (m['h']*0.5 if m else 20)))
along('6_paraiso_oswaldo_cruz', n-9, n-2)
mid = cl[n//2]
v = np.array(cl[-1]) - np.array(cl[0]); v = v/np.linalg.norm(v); perp = np.array([-v[1], v[0]])
views.append(['7_aereo_avenida_toda', [mid[0]+perp[0]*-1100, mid[1]+perp[1]*-1100, 800.0], [mid[0], mid[1], 0.0]])
views.append(['8_aereo_masp', [-170.0, 190.0, 160.0], [10.0, -10.0, 5.0]])
scene['views'] = views
json.dump(scene, open(os.path.join(DATA, 'paulista_scene.json'), 'w'), separators=(',', ':'))
print('views', [(v[0], [round(x) for x in v[1]]) for v in views])
# largura entre carriagens (canteiro)
dists = []
for p in pts[::3]:
    c, dd = nearest(p); dists.append(dd)
dists = sorted(dists)
print('distancia pista-eixo: mediana', round(dists[len(dists)//2], 1), 'p90', round(dists[int(len(dists)*0.9)], 1), 'min', round(dists[0], 1))

json.dump(names_seen, open(os.path.join(DATA, 'names.json'), 'w'), ensure_ascii=False, indent=0)
for k_, v in sorted(names_seen.items(), key=lambda kv: -kv[1][1])[:60]: print(k_, v)
