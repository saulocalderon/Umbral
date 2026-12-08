# 1brau - Paulista v4: gera as malhas (glb) dos predios, ruas, calcadas, canteiro e parques, e a cena
# v4_scene.json (arvores, lanchonete, vistas) para o Unreal. Plantas e alturas: camada unificada
# (GeoSampa, CC BY-SA 4.0); ruas, parques e complementos: OpenStreetMap (ODbL 1.0).
# Dados de entrada (fora do Git), todos dentro de --data:
#   osm-tiles/tNN.json            extratos Overpass em blocos (fetch_osm_tiles.py)
#   eixo_paulista.json            eixo da Av. Paulista no OSM (fetch_osm_tiles.py)
#   osm_extra.json                arvores/enderecos/marcos do OSM (fetch_osm_tiles.py --extra)
#   dados/predios_paulista.geojsonl.gz, dados/wfs_geoportal_arvore.json,
#   dados/wfs_geoportal_cobertura_vegetal.json          (coleta.py)
# Paleta de cores: paleta_fallback.json (nesta pasta). Piloto de cores: opcional (--cores-piloto).
# Uso: python prep_v4.py --data <pasta-de-dados> [--out <pasta-de-saida>]
import json, gzip, math, glob, hashlib, random, struct, os, csv, collections
import numpy as np
import shapely
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box, shape
from shapely.ops import unary_union
from shapely import STRtree
from pyproj import Transformer
import argparse
HERE = os.path.dirname(os.path.abspath(__file__))
_ap = argparse.ArgumentParser(description='Gera as malhas glb e a cena v4_scene.json da Av. Paulista.')
_ap.add_argument('--data', default=os.environ.get('UMBRAL_PAULISTA_DADOS', os.path.join(HERE, 'dados-paulista')), help='pasta com osm-tiles/, eixo_paulista.json, osm_extra.json e dados/')
_ap.add_argument('--out', default=None, help='pasta de saida (padrao: <data>/out)')
_ap.add_argument('--paleta', default=os.path.join(HERE, 'paleta_fallback.json'))
_ap.add_argument('--cores-piloto', default=None, help='CSV opcional do piloto de cores da Paulista (KartaView/OSM)')
_a = _ap.parse_args()
DATA = os.path.abspath(_a.data)
OUT = os.path.abspath(_a.out) if _a.out else os.path.join(DATA, 'out')
os.makedirs(os.path.join(OUT, 'glb'), exist_ok=True)
lat0, lon0 = -23.561485942857143, -46.65597354285714
R = 6378137.0
KX = math.pi / 180 * R * math.cos(lat0 * math.pi / 180); KY = math.pi / 180 * R
def ll2xy(lon, lat): return ((lon - lon0) * KX, (lat - lat0) * KY)
T = Transformer.from_crs(31983, 4326, always_xy=True)
def utm2xy_arr(a):
    lo, la = T.transform(a[:, 0], a[:, 1]); return np.column_stack([(lo - lon0) * KX, (la - lat0) * KY])
def H(s): return int(hashlib.md5(str(s).encode()).hexdigest()[:8], 16)
def lin(h):
    h = h.lstrip('#'); out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return out
NAMED = {'black': '#222222', 'white': '#f2f2f2', 'grey': '#8c8c8c', 'gray': '#8c8c8c', 'silver': '#b8b8b8', 'red': '#b03030', 'maroon': '#702020',
         'brown': '#7a5236', 'beige': '#d8c8a8', 'yellow': '#d8c050', 'orange': '#d07a30', 'blue': '#4a6a9a', 'green': '#5a7a4a', 'pink': '#d8a0a0', 'tan': '#c8b090'}
def colhex(s):
    if not s: return None
    s = s.strip().lower().split(';')[0]
    if s.startswith('#') and len(s) in (4, 7):
        if len(s) == 4: s = '#' + ''.join(c * 2 for c in s[1:])
        return s
    return NAMED.get(s)
# ---------------------------------------------------------------- OSM (tiles v3)
els = {}
for fn in sorted(glob.glob(os.path.join(DATA, 'osm-tiles', 't*.json'))):
    for e in json.load(open(fn))['elements']: els[(e['type'], e['id'])] = e
def elpoly(e):
    try:
        if e['type'] == 'way':
            pts = [ll2xy(p['lon'], p['lat']) for p in e.get('geometry', [])]
            return Polygon(pts).buffer(0) if len(pts) >= 4 else None
        from shapely.ops import polygonize
        lines = [LineString([ll2xy(p['lon'], p['lat']) for p in m['geometry']]) for m in e.get('members', []) if m.get('role') == 'outer' and len(m.get('geometry', [])) > 1]
        ps = list(polygonize(unary_union(lines))); return unary_union(ps).buffer(0) if ps else None
    except Exception: return None
def num(s):
    import re
    if not s: return None
    v = [float(x.replace(',', '.')) for x in re.findall(r'\d+(?:[.,]\d+)?', s)]
    return max(v) if v else None
osm_b = []
for (t, i), e in els.items():
    tg = e.get('tags', {})
    if 'building' in tg and tg.get('building') != 'roof':
        g = elpoly(e)
        if g is None or g.is_empty or g.area < 8: continue
        osm_b.append({'id': i, 'g': g, 'tags': tg})
print('osm predios', len(osm_b))
otree = STRtree([b['g'] for b in osm_b])
# eixo da Paulista
pl = json.load(open(os.path.join(DATA, 'eixo_paulista.json')))['elements']
def _ll2xy(p): return ((p['lon'] - lon0) * KX, (p['lat'] - lat0) * KY)
_pts = [_ll2xy(p) for e in pl for p in e['geometry']]
_mx = sum(p[0] for p in _pts) / len(_pts); _my = sum(p[1] for p in _pts) / len(_pts)
_A = np.array([[p[0] - _mx, p[1] - _my] for p in _pts]); _u, _s, _vt = np.linalg.svd(_A, full_matrices=False); _ax = _vt[0]
if _ax[0] < 0: _ax = -_ax      # eixo aponta de oeste (Consolacao) para leste (Paraiso)
_proj = _A @ _ax
_bins = {}
for _p, _t in zip(_pts, _proj): _bins.setdefault(int(_t // 40), []).append(_p)
cl = np.array([[sum(q[0] for q in v) / len(v), sum(q[1] for q in v) / len(v)] for k, v in sorted(_bins.items())])
CL = LineString(cl)
def dcl(x, y): return CL.distance(Point(x, y))
# MASP
masp_ids = [1370081491, 1370081494, 1370081495]
masp_g = unary_union([elpoly(els[('way', i)]) for i in masp_ids if ('way', i) in els]).buffer(3.0)
print('MASP area', round(masp_g.area))
# ---------------------------------------------------------------- GeoSampa (camada unificada)
gs = []
for line in gzip.open(os.path.join(DATA, 'dados', 'predios_paulista.geojsonl.gz'), 'rt', encoding='utf-8'):
    ft = json.loads(line); p = ft['properties']; geo = ft['geometry']
    polys = geo['coordinates'] if geo['type'] == 'MultiPolygon' else [geo['coordinates']]
    for pc in polys:
        rings = [utm2xy_arr(np.array(r)) for r in pc]
        try:
            g = Polygon(rings[0], rings[1:]).buffer(0)
        except Exception: continue
        if g.is_empty or g.area < 6: continue
        h = p.get('altura_corrigida_m') or p.get('altura_original_m')
        gs.append({'id': p['id'], 'g': g, 'h': float(h) if h else None})
print('geosampa pecas', len(gs))
gs = [b for b in gs if dcl(b['g'].centroid.x, b['g'].centroid.y) < 560]
gs = [b for b in gs if not masp_g.contains(b['g'].centroid)]
print('geosampa no corredor (sem MASP)', len(gs))
gtree = STRtree([b['g'] for b in gs])
# OSM preenche lacunas (predios OSM sem cobertura GeoSampa)
added = 0
for b in osm_b:
    g = b['g']
    if dcl(g.centroid.x, g.centroid.y) >= 560 or masp_g.contains(g.centroid) or str(b['tags'].get('layer', '')).startswith('-'): continue
    idx = gtree.query(g)
    cov = sum(gs[k]['g'].intersection(g).area for k in idx) if len(idx) else 0
    if cov < 0.3 * g.area:
        tg = b['tags']
        h = num(tg.get('height')) or ((num(tg.get('building:levels')) or 0) * 3.2) or 9.0
        gs.append({'id': 'osm%d' % b['id'], 'g': g, 'h': h, 'osmfill': True}); added += 1
print('lacunas preenchidas com OSM', added)
# ---------------------------------------------------------------- grupos (predio) e atributos
pilot = {}
if _a.cores_piloto and os.path.isfile(_a.cores_piloto):
    for r in csv.DictReader(open(_a.cores_piloto, encoding='utf-8')):
        try: pilot[int(r['osm_id'])] = r
        except Exception: pass
PAL = json.load(open(_a.paleta, encoding='utf-8'))['classes']
LMK = {'conjunto nacional': 'CN', 'edifício gazeta': 'GAZETA', 'casa das rosas': 'ROSAS', 'itaú cultural': 'ITAU', 'pietro maria bardi': 'MASP2',
       'luís eulálio de bueno vidigal': 'FIESP', 'shopping center 3': 'SC3', 'shopping cidade são paulo': 'SCSP'}
FIESP_TOWER = 407381479; FIESP_BASE = 115800684
osm_by_id = {b['id']: b for b in osm_b}
for b in gs:
    c = b['g'].representative_point()
    hits = [osm_b[k] for k in otree.query(c) if osm_b[k]['g'].contains(c)]
    ob = min(hits, key=lambda q: q['g'].area) if hits else None
    b['osm'] = ob['id'] if ob else None
    b['lm'] = None
    for q in hits:
        qn = (q['tags'].get('name') or '').lower()
        for k_, v_ in LMK.items():
            if k_ in qn: b['lm'] = v_
        if q['id'] in (FIESP_TOWER, FIESP_BASE): b['lm'] = 'FIESP'
    b['tags'] = ob['tags'] if ob else {}
    if b['h'] is None or b['h'] <= 0:
        b['h'] = num(b['tags'].get('height')) or ((num(b['tags'].get('building:levels')) or 0) * 3.2) or 7.0
    b['h'] = max(2.6, min(b['h'], 175.0))
# grupo: osm id quando existe, senao cluster por contato
nogrp = [b for b in gs if b['osm'] is None]
U = unary_union([b['g'].buffer(0.3) for b in nogrp])
Ug = list(getattr(U, 'geoms', [U])); utree = STRtree(Ug)
for b in nogrp:
    c = b['g'].representative_point(); k = [j for j in utree.query(c) if Ug[j].contains(c)]
    b['grp'] = 'c%d' % (k[0] if k else H(b['id']))
for b in gs:
    if b['osm'] is not None: b['grp'] = 'o%d' % b['osm']
G = collections.defaultdict(list)
for b in gs: G[b['grp']].append(b)
def pick(lst, key): return lst[H(key) % len(lst)]
grpinfo = {}
for gk, L in G.items():
    Hmax = max(b['h'] for b in L); area = sum(b['g'].area for b in L)
    tg = L[0]['tags']; nm = (tg.get('name') or '').lower(); oid = L[0]['osm']
    lm = next((b['lm'] for b in L if b['lm']), None)
    if Hmax <= 10 and area < 400: cls = 'casa_baixa_reboco'
    elif area >= 600 and Hmax <= 12: cls = 'comercio_galpao'
    elif Hmax <= 40: cls = 'predio_residencial_medio'
    else: cls = 'torre_alta'
    if (tg.get('building:material') or '') == 'concrete': cls = 'concreto_aparente_modernista'
    fac = colhex(tg.get('building:colour')); roof = colhex(tg.get('roof:colour'))
    src_fac = 'osm' if fac else None
    pr = pilot.get(oid)
    if not fac and pr and pr.get('fachada_usar_real') == 'True' and pr.get('fachada_hex', '').startswith('#') and 'fallback' not in pr.get('fachada_fonte', ''):
        fac = pr['fachada_hex']; src_fac = 'kartaview'
    if not fac: fac = pick(PAL[cls]['fachada'], gk); src_fac = src_fac or 'paleta'
    if not roof: roof = pick(PAL[cls]['telhado'], gk + 'r')
    r = H(gk + 'f') % 100
    if Hmax > 45: ftype = 'glass' if r < 50 else ('ribbon' if r < 75 else 'punched')
    elif Hmax > 12: ftype = 'punched' if r < 70 else 'ribbon'
    else: ftype = 'punched' if area < 1500 else 'plain'
    fh = 3.6 if ftype in ('glass', 'ribbon') else 2.9
    if lm == 'CN': ftype, fac, fh = 'ribbon', '#ece8de', 3.4
    if lm == 'GAZETA': ftype, fac, fh = 'ribbon', '#c4c7c9', 3.5
    if lm == 'ROSAS': ftype, fac, fh = 'punched', '#d6a39c', 4.2
    if lm == 'ITAU': ftype, fac, fh = 'glass', '#2c3136', 3.8
    if lm == 'FIESP': ftype, fac, fh = 'glass', '#45494d', 3.7
    if lm == 'MASP2': ftype, fac = 'ribbon', '#7e7b76'
    if fac == '#ff0000': fac = '#b81d24'
    grpinfo[gk] = {'H': Hmax, 'cls': cls, 'fac': fac, 'roof': roof, 'ftype': ftype, 'fh': fh, 'lm': lm, 'name': tg.get('name'), 'src': src_fac, 'osm': oid}
print('grupos', len(grpinfo), collections.Counter(v['ftype'] for v in grpinfo.values()), collections.Counter(v['src'] for v in grpinfo.values()))
print('landmarks', collections.Counter(v['lm'] for v in grpinfo.values() if v['lm']))
# ---------------------------------------------------------------- referencial do MASP (mesmo do teste do MASP)
_mw = els.get(('way', 1370081491))
_mp = elpoly(_mw); _mrr = _mp.minimum_rotated_rectangle; _c = list(_mrr.exterior.coords)
_edges = [(_c[i], _c[i + 1]) for i in range(4)]
_L = max(_edges, key=lambda e: math.hypot(e[1][0] - e[0][0], e[1][1] - e[0][1]))
_mang = math.degrees(math.atan2(_L[1][1] - _L[0][1], _L[1][0] - _L[0][0]))
if _mang < 0: _mang += 180.0      # mesma convencao de sentido do teste do MASP
_mc = _mrr.centroid
_np = CL.interpolate(CL.project(Point(_mc.x, _mc.y)))
masp_ref = {'cx': _mc.x, 'cy': _mc.y, 'yaw_enu': _mang, 'paulista_pt': [_np.x, _np.y]}
print('MASP referencial', {k: (round(v, 2) if isinstance(v, float) else [round(q, 2) for q in v]) for k, v in masp_ref.items()})
# ---------------------------------------------------------------- ruas / calcadas / canteiro / parques (OSM)
road_lines = []; pau_lines = []
for (t, i), e in els.items():
    tg = e.get('tags', {})
    if 'highway' in tg and e['type'] == 'way':
        hw = tg['highway']
        w = {'trunk': 14, 'primary': 12, 'secondary': 10, 'tertiary': 9, 'residential': 7.5, 'unclassified': 7, 'living_street': 6, 'service': 4.5}.get(hw)
        if w is None: continue
        pau = tg.get('name') == 'Avenida Paulista'
        ln = num(tg.get('lanes'))
        if ln and hw != 'service': w = max(w, ln * 3.2)
        if pau: w = max(3.3 * (ln or 4), 6.6)
        pts = [ll2xy(p['lon'], p['lat']) for p in e.get('geometry', [])]
        if len(pts) < 2: continue
        L = LineString(pts)
        if CL.distance(L) > 700: continue
        road_lines.append((L, w, hw))
        if pau: pau_lines.append((L, w, int(ln or 4)))
asph = unary_union([L.buffer(w / 2.0, cap_style='flat' if hw == 'service' else 'round', quad_segs=4) for L, w, hw in road_lines]).buffer(0)
walk = unary_union([L.buffer(w / 2.0 + 3.2, quad_segs=4) for L, w, hw in road_lines if hw != 'service']).buffer(0).difference(asph)
med = CL.buffer(1.7, cap_style='flat').intersection(asph.buffer(0.5))
print('asfalto km2', round(asph.area / 1e6, 3), 'calcada', round(walk.area / 1e6, 3))
parks = []
for (t, i), e in els.items():
    tg = e.get('tags', {})
    if tg.get('leisure') in ('park', 'garden') or tg.get('landuse') == 'grass':
        g = elpoly(e)
        if g is not None and not g.is_empty and CL.distance(g) < 600: parks.append((g, tg.get('name', '')))
park_u = unary_union([g for g, n in parks]).difference(asph).buffer(0) if parks else Polygon()
trianon = unary_union([g for g, n in parks if 'trianon' in n.lower()]) if parks else Polygon()
# ---------------------------------------------------------------- arvores
SPECIES = ['tipuana', 'sibipiruna', 'ipe_amarelo', 'ipe_roxo', 'ipe_verde', 'pequena', 'palmeira', 'mata', 'quaresmeira']
def sp_from_name(n):
    n = (n or '').lower()
    if 'tipuana' in n: return 'tipuana'
    if 'sibipiruna' in n: return 'sibipiruna'
    if 'ipê amarelo' in n or 'ipe amarelo' in n: return 'ipe_amarelo'
    if 'ipê roxo' in n: return 'ipe_roxo'
    if 'ipê' in n: return 'ipe_verde'
    if any(k in n for k in ('fênix', 'fenix', 'palmeira', 'jeriv', 'areca')): return 'palmeira'
    if 'quaresmeira' in n: return 'quaresmeira'
    if n: return 'pequena'
    return None
STREET_MIX = [('pequena', 33), ('sibipiruna', 17), ('tipuana', 15), ('ipe_verde', 6), ('ipe_amarelo', 5), ('ipe_roxo', 5), ('quaresmeira', 5), ('palmeira', 4), ('mata', 10)]
PARK_MIX = [('mata', 62), ('tipuana', 12), ('palmeira', 10), ('sibipiruna', 8), ('ipe_amarelo', 4), ('ipe_roxo', 4)]
def mix(lst, key):
    r = H(key) % sum(w for _, w in lst)
    for s, w in lst:
        if r < w: return s
        r -= w
    return lst[0][0]
bld_u = unary_union([b['g'] for b in gs]); btree = STRtree([b['g'] for b in gs])
def in_bld(p): return any(gs[k]['g'].contains(p) for k in btree.query(p))
atree = STRtree(list(getattr(asph, 'geoms', [asph])))
trees = []; drop = collections.Counter()
tf = json.load(open(os.path.join(DATA, 'dados', 'wfs_geoportal_arvore.json')))['features']
for f in tf:
    x, y = utm2xy_arr(np.array([f['geometry']['coordinates'][:2]]))[0]
    p = Point(x, y)
    if dcl(x, y) > 580: drop['longe'] += 1; continue
    if masp_g.contains(p): drop['masp'] += 1; continue
    if in_bld(p): drop['predio'] += 1; continue
    if asph.contains(p):
        q = asph.exterior if isinstance(asph, Polygon) else None
        bd = asph.boundary; d = bd.project(p); bp = bd.interpolate(d)
        vx, vy = bp.x - x, bp.y - y; n = math.hypot(vx, vy) or 1
        x, y = bp.x + vx / n * 1.2, bp.y + vy / n * 1.2
        if asph.contains(Point(x, y)) or in_bld(Point(x, y)): drop['rua'] += 1; continue
        drop['movida'] += 1
    pr = f['properties']; s = sp_from_name(pr.get('nm_vulgar_especie')) or mix(STREET_MIX, pr['cd_identificador'])
    h = pr.get('qt_altura_arvore'); cr = pr.get('qt_diametro_copa')
    trees.append([round(x, 2), round(y, 2), s, float(h) if h and h > 2 else None, float(cr) if cr and cr > 1 else None, 'geosampa'])
print('arvores GeoSampa usadas', len(trees), dict(drop))
# OSM natural=tree
ex = json.load(open(os.path.join(DATA, 'osm_extra.json')))['elements']
ttree = STRtree([Point(t[0], t[1]) for t in trees])
no = 0
for e in ex:
    if e.get('tags', {}).get('natural') == 'tree' and e['type'] == 'node':
        x, y = ll2xy(e['lon'], e['lat']); p = Point(x, y)
        if dcl(x, y) > 580 or in_bld(p) or asph.contains(p): continue
        if len(ttree.query(p.buffer(3))): continue
        trees.append([round(x, 2), round(y, 2), sp_from_name(e['tags'].get('species:pt') or e['tags'].get('name')) or mix(PARK_MIX, e['id']), None, None, 'osm']); no += 1
print('arvores OSM extra', no)
# copa (cobertura vegetal GeoSampa): completa onde a copa mapeada nao tem arvore pontual
cov = json.load(open(os.path.join(DATA, 'dados', 'wfs_geoportal_cobertura_vegetal.json')))['features']
rng = random.Random(7)
pts_all = STRtree([Point(t[0], t[1]) for t in trees])
fill = []
for f in cov:
    p = f['properties']; cat = p['tx_descricao_categoria_subcategoria']
    if not ('arbórea' in cat or 'Maciços' in cat) or cat.startswith('Baixa'): continue
    g0 = shape(f['geometry'])
    rings = [utm2xy_arr(np.array(r.coords)) for r in [g0.exterior]]
    holes = [utm2xy_arr(np.array(r.coords)) for r in g0.interiors]
    g = Polygon(rings[0], holes).buffer(0)
    if g.is_empty or CL.distance(g) > 560: continue
    g = g.difference(asph)
    if g.is_empty: continue
    intri = trianon.buffer(5).contains(g.representative_point()) if not trianon.is_empty else False
    per = 40.0 if intri else 70.0
    need = int(g.area / per) - len(pts_all.query(g))
    if need <= 0: continue
    minx, miny, maxx, maxy = g.bounds; k = 0; tries = 0
    while k < need and tries < need * 30:
        tries += 1
        q = Point(rng.uniform(minx, maxx), rng.uniform(miny, maxy))
        if g.contains(q) and not in_bld(q):
            fill.append([round(q.x, 2), round(q.y, 2), mix(PARK_MIX if intri else STREET_MIX, '%f%f' % (q.x, q.y)), None, None, 'copa_trianon' if intri else 'copa']); k += 1
fill.sort(key=lambda t: (t[5] != 'copa_trianon', dcl(t[0], t[1])))
fill = fill[:9000]
trees += fill
print('arvores por copa mapeada', len(fill), collections.Counter(t[5] for t in fill), 'total', len(trees))
print('especies', collections.Counter(t[2] for t in trees))
# ---------------------------------------------------------------- lanchonete (Av. Paulista 1000)
px, py = ll2xy(-46.651918, -23.5648865)
cand = sorted(gs, key=lambda b: b['g'].distance(Point(px, py)))[:6]
best = None
for b in cand:
    ring = list(b['g'].exterior.coords)
    for a, c in zip(ring, ring[1:]):
        L = math.hypot(c[0] - a[0], c[1] - a[1])
        if L < 6: continue
        mx, my = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2
        d = dcl(mx, my)
        sc = d + b['g'].distance(Point(px, py)) * 0.5 - min(L, 14) * 0.2
        if best is None or sc < best[0]: best = (sc, a, c, b)
_, a, c, bb = best
ang = math.atan2(c[1] - a[1], c[0] - a[0]); L = math.hypot(c[0] - a[0], c[1] - a[1])
mx, my = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2
nx, ny = -math.sin(ang), math.cos(ang)
if bb['g'].contains(Point(mx + nx * 1.0, my + ny * 1.0)): nx, ny = -nx, -ny
W = min(L - 1.0, 13.0)
def sb(off, z0, depth, sz, width, hexc, kind):
    return [round(mx + nx * off, 3), round(my + ny * off, 3), z0, width, depth, sz, round(math.degrees(ang), 2), hexc, kind]
store = [sb(0.06, 0.12, 0.12, 3.6, W, '#1d2328', 'vidro'),
         sb(0.10, 3.7, 0.2, 1.3, W, '#c8102e', 'faixa'),
         sb(0.22, 3.72, 0.06, 0.18, W, '#ffc72c', 'acento'),
         sb(0.22, 4.85, 0.06, 0.15, W, '#ffc72c', 'acento'),
         sb(1.2, 3.45, 2.2, 0.22, W + 0.4, '#c8102e', 'marquise')]
for k in range(5):
    off = -W / 2 + (k + 0.5) * W / 5
    store.append([round(mx + nx * 0.14 + math.cos(ang) * off, 3), round(my + ny * 0.14 + math.sin(ang) * off, 3), 0.12, 0.12, 0.08, 3.6, round(math.degrees(ang), 2), '#2a2a2a', 'caixilho'])
sign = {'x': mx + nx * 0.25, 'y': my + ny * 0.25, 'z': 4.05, 'yaw': math.degrees(ang), 'nx': nx, 'ny': ny, 'text': 'LANCHONETE'}
print('lanchonete: predio', bb['id'], bb.get('osm'), 'fachada %.1fm' % L, 'dist eixo %.1f' % dcl(mx, my))
# ---------------------------------------------------------------- malhas (glb)
CELL = 400.0
class Mesh:
    def __init__(s): s.P = []; s.N = []; s.C = []; s.U0 = []; s.U1 = []; s.I = []
    def tri_fan(s, pts, nrm, col, uvs, u1):
        b = len(s.P)
        for p, uv in zip(pts, uvs): s.P.append(p); s.N.append(nrm); s.C.append(col); s.U0.append(uv); s.U1.append(u1)
        return b
    def quad(s, p0, p1, p2, p3, nrm, col, uv, u1):
        b = s.tri_fan([p0, p1, p2, p3], nrm, col, uv, u1); s.I += [b, b + 1, b + 2, b, b + 2, b + 3]
    def tris(s, tri_pts, nrm, col, uvf, u1):
        for t in tri_pts:
            b = s.tri_fan(t, nrm, col, [uvf(p) for p in t], u1); s.I += [b, b + 1, b + 2]
# ENU -> glTF (x=E, y=U, z=-N), RH; CCW visto de fora
def G3(x, y, z, o): return (x - o[0], z, -(y - o[1]))
def wall_ring(m, ring, z0, z1, col, code, o, fh, seed, taper=None, outward_ccw=True):
    pts = list(ring.coords)
    if outward_ccw != ring.is_ccw: pts = pts[::-1]
    s = 0.0
    cx, cy = taper[1] if taper else (0, 0)
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 0.05: continue
        if taper:
            f = taper[0]; at = (cx + (a[0] - cx) * f, cy + (a[1] - cy) * f); bt = (cx + (b[0] - cx) * f, cy + (b[1] - cy) * f)
        else: at, bt = a, b
        # quad CCW visto de fora: anel CCW (ENU) -> fora fica a direita do sentido? em ENU CCW, fora = direita do percurso
        nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
        nrm = (nx, 0.0, -ny)
        p0 = G3(a[0], a[1], z0, o); p1 = G3(b[0], b[1], z0, o); p2 = G3(bt[0], bt[1], z1, o); p3 = G3(at[0], at[1], z1, o)
        hgt = z1 - z0
        m.quad(p0, p1, p2, p3, nrm, col + [code], [(s, z0), (s + L, z0), (s + L, z1), (s, z1)], (seed, fh))
        s += L
def tri_poly(g):
    out = []
    for t in shapely.constrained_delaunay_triangles(g).geoms:
        c = list(t.exterior.coords)[:3]
        if Polygon(c).area < 1e-4: continue
        if not LineString(c + [c[0]]).is_ring: continue
        if not Polygon(c).exterior.is_ccw: c = c[::-1]
        out.append(c)
    return out
def flat(m, g, z, col, code, o, u1=(0.0, 0.0), down=False):
    for pg in getattr(g, 'geoms', [g]):
        if pg.is_empty or pg.geom_type != 'Polygon' or pg.area < 0.05: continue
        for t in tri_poly(pg):
            # CCW em ENU visto de cima -> em glTF (x, y=up, z=-N) continua CCW visto de cima (+y)? x=E, -z=N: sim, mantem
            tt = t if not down else t[::-1]
            m.tris([[G3(p[0], p[1], z, o) for p in tt]], (0.0, -1.0 if down else 1.0, 0.0), col + [code], lambda q: (q[0] + o[0], -(q[2]) + o[1]), u1)
CODE = {'asfalto': 0.05, 'calcada': 0.15, 'grama': 0.25, 'telhado': 0.35, 'punched': 0.45, 'ribbon': 0.55, 'glass': 0.65, 'plain': 0.75, 'loja': 0.85, 'faixa': 0.95}
cells = collections.defaultdict(lambda: {'B': Mesh(), 'G': Mesh()})
def cell_of(x, y): return (int(math.floor(x / CELL)), int(math.floor(y / CELL)))
def corigin(k): return ((k[0] + 0.5) * CELL, (k[1] + 0.5) * CELL)
nb = 0
for b in gs:
    gi = grpinfo[b['grp']]; g = b['g']
    k = cell_of(g.centroid.x, g.centroid.y); o = corigin(k); m = cells[k]['B']
    fac = lin(gi['fac']); roof = lin(gi['roof'])
    seed = (H(b['grp']) % 1000) / 1000.0
    taper = None
    h = b['h']
    if gi['lm'] == 'FIESP' and h > 40:
        taper = (0.78, (g.centroid.x, g.centroid.y))
    ftype = gi['ftype'] if h > 4.5 or gi['ftype'] == 'plain' else 'punched'
    pgs = getattr(g, 'geoms', [g])
    for pg in pgs:
        if pg.geom_type != 'Polygon': continue
        wall_ring(m, pg.exterior, 0.0, h, fac, CODE[ftype], o, gi['fh'], seed, taper, True)
        for hole in pg.interiors: wall_ring(m, hole, 0.0, h, fac, CODE[ftype], o, gi['fh'], seed, taper, False)
        top = pg if not taper else shapely.affinity.scale(pg, taper[0], taper[0], origin=taper[1])
        flat(m, top, h, roof, CODE['telhado'], o, (seed, 0.0))
    nb += 1
print('pecas de predio em malha', nb)
def add_flat_layer(geom, z, hexc, code, kind, curb=None):
    col = lin(hexc)
    for k in set(cell_of(x, y) for x in np.arange(geom.bounds[0], geom.bounds[2] + CELL, CELL) for y in np.arange(geom.bounds[1], geom.bounds[3] + CELL, CELL)):
        o = corigin(k); cb = box(k[0] * CELL, k[1] * CELL, (k[0] + 1) * CELL, (k[1] + 1) * CELL)
        part = geom.intersection(cb)
        if part.is_empty: continue
        m = cells[k]['G']
        flat(m, part, z, col, code, o)
        if curb:
            for pg in getattr(part, 'geoms', [part]):
                if pg.geom_type != 'Polygon': continue
                for r in [pg.exterior] + list(pg.interiors):
                    wall_ring(m, r, 0.0, z, lin(curb), CODE['calcada'], o, 3.0, 0.0, None, r is pg.exterior)
add_flat_layer(asph, 0.02, '#2b2c2e', CODE['asfalto'], 'asfalto')
add_flat_layer(walk, 0.15, '#b9b4a8', CODE['calcada'], 'calcada', curb='#9e9a92')
add_flat_layer(park_u.difference(walk).buffer(0), 0.06, '#3f6a2a', CODE['grama'], 'grama')
add_flat_layer(med, 0.22, '#4a7a30', CODE['grama'], 'canteiro', curb='#a9a49a')
# faixas de pista na Paulista
marks = []
for L, w, ln in pau_lines:
    if ln < 2: continue
    for i in range(1, ln):
        off = -w / 2 + i * w / ln
        try: oL = L.offset_curve(off)
        except Exception: continue
        if oL.is_empty: continue
        for part in getattr(oL, 'geoms', [oL]):
            d = 0.0
            while d < part.length - 3:
                seg = shapely.ops.substring(part, d, d + 3.0)
                marks.append(seg.buffer(0.07, cap_style='flat')); d += 9.0
mk = unary_union(marks).difference(med.buffer(0.2)) if marks else Polygon()
add_flat_layer(mk, 0.035, '#e8e8e2', CODE['faixa'], 'faixa')
# faixas de pedestre nas esquinas da Paulista (zebra)
zebras = []
for L, w, hw in road_lines:
    if hw in ('service',) or L.distance(CL) > 30: continue
    ip = L.intersection(CL.buffer(14))
    if ip.is_empty: continue
    pass
print('celulas', len(cells))
# ---------------------------------------------------------------- glb writer
def write_glb(path, m):
    P = np.array(m.P, np.float32); N = np.array(m.N, np.float32); C = np.array(m.C, np.float32)
    U0 = np.array(m.U0, np.float32); U1 = np.array(m.U1, np.float32); I = np.array(m.I, np.uint32)
    nrm = np.linalg.norm(N, axis=1, keepdims=True); N = N / np.maximum(nrm, 1e-6)
    blobs = [I.tobytes(), P.tobytes(), N.tobytes(), C.tobytes(), U0.tobytes(), U1.tobytes()]
    views = []; off = 0; binb = b''
    for i, bl in enumerate(blobs):
        pad = (-len(bl)) % 4
        views.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(bl), **({'target': 34963} if i == 0 else {'target': 34962})})
        binb += bl + b'\x00' * pad; off += len(bl) + pad
    acc = [{'bufferView': 0, 'componentType': 5125, 'count': int(len(I)), 'type': 'SCALAR'},
           {'bufferView': 1, 'componentType': 5126, 'count': int(len(P)), 'type': 'VEC3', 'min': P.min(0).tolist(), 'max': P.max(0).tolist()},
           {'bufferView': 2, 'componentType': 5126, 'count': int(len(P)), 'type': 'VEC3'},
           {'bufferView': 3, 'componentType': 5126, 'count': int(len(P)), 'type': 'VEC4'},
           {'bufferView': 4, 'componentType': 5126, 'count': int(len(P)), 'type': 'VEC2'},
           {'bufferView': 5, 'componentType': 5126, 'count': int(len(P)), 'type': 'VEC2'}]
    gj = {'asset': {'version': '2.0', 'generator': 'Umbral prep_v4'}, 'scene': 0, 'scenes': [{'nodes': [0]}],
          'nodes': [{'mesh': 0, 'name': os.path.basename(path)[:-4]}],
          'meshes': [{'name': os.path.basename(path)[:-4], 'primitives': [{'attributes': {'POSITION': 1, 'NORMAL': 2, 'COLOR_0': 3, 'TEXCOORD_0': 4, 'TEXCOORD_1': 5}, 'indices': 0, 'mode': 4}]}],
          'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': len(binb)}]}
    js = json.dumps(gj, separators=(',', ':')).encode(); js += b' ' * ((-len(js)) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binb)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(binb), 0x004E4942)); f.write(binb)
glbs = []
for k, d in cells.items():
    for kind in ('B', 'G'):
        m = d[kind]
        if not m.I: continue
        if len(m.P) > 2_000_000: print('AVISO celula grande', k, kind, len(m.P))
        nm = 'P4_%s_%d_%d' % (kind, k[0] + 50, k[1] + 50)
        write_glb(OUT + '/glb/' + nm + '.glb', m)
        o = corigin(k)
        glbs.append({'name': nm, 'kind': kind, 'ox': o[0], 'oy': o[1], 'verts': len(m.P), 'tris': len(m.I) // 3})
# calibracao: caixa E 0..1, N 0..2, U 0..3 (metros)
cm = Mesh()
def cbox(m, x0, x1, y0, y1, z0, z1):
    g = box(x0, y0, x1, y1); wall_ring(m, g.exterior, z0, z1, [1, 1, 1], 0.75, (0, 0), 3.0, 0.0); flat(m, g, z1, [1, 1, 1], 0.35, (0, 0))
cbox(cm, 0, 1, 0, 2, 0, 3)
write_glb(OUT + '/glb/P4_calib.glb', cm)
print('glbs', len(glbs), 'verts', sum(g['verts'] for g in glbs), 'tris', sum(g['tris'] for g in glbs))
# ---------------------------------------------------------------- vistas
def clp(f):
    return CL.interpolate(f, normalized=True)
axis = np.array(cl[-1]) - np.array(cl[0]); axis = axis / np.linalg.norm(axis); perp = np.array([-axis[1], axis[0]])
def along(name, f0, f1, z0, z1, lat=0.0):
    a = clp(f0); b = clp(f1)
    return [name, [a.x + perp[0] * lat, a.y + perp[1] * lat, z0], [b.x, b.y, z1]]
def proj(x, y): return CL.project(Point(x, y), normalized=True)
def lmc(tag):
    L = [b for b in gs if grpinfo[b['grp']]['lm'] == tag]
    if not L: return None
    g = unary_union([b['g'] for b in L]); return g.centroid.x, g.centroid.y, max(b['h'] for b in L)
views = []
views.append(along('1_consolacao', 0.03, 0.12, 3.0, 8.0))
c = lmc('CN')
if c:
    f = proj(c[0], c[1]); a = clp(f + 0.025)
    views.append(['2_conjunto_nacional', [a.x, a.y, 2.5], [c[0], c[1], 22.0]])
c = lmc('FIESP')
if c:
    f = proj(c[0], c[1]); a = clp(f - 0.05)
    views.append(['4_fiesp', [a.x, a.y, 3.0], [c[0], c[1], 40.0]])
# lanchonete: pedestre na calcada em frente, olhando a fachada
sx, sy = mx + nx * 14 + math.cos(ang) * 9, my + ny * 14 + math.sin(ang) * 9
views.append(['5_lanchonete_paulista_1000', [sx, sy, 1.7], [mx, my, 3.2]])
views.append(along('6_paraiso', 0.86, 0.97, 3.0, 8.0))
a = clp(0.0)
views.append(['7_aereo_avenida_toda', [a.x - axis[0] * 650 - perp[0] * 300, a.y - axis[1] * 650 - perp[1] * 300, 520.0], [clp(0.55).x, clp(0.55).y, 0.0]])
views.append(['8_aereo_masp_trianon', [-260.0, -40.0, 190.0], [20.0, 40.0, 5.0]])
for v in views: v[1] = [round(q, 2) for q in v[1]]; v[2] = [round(q, 2) for q in v[2]]
scene = {'version': 4, 'origin': [lat0, lon0], 'glbs': glbs, 'cell': CELL, 'trees': trees, 'species': SPECIES, 'store': store, 'sign': sign, 'views': views,
         'cl': cl.tolist(), 'masp': masp_ref, 'stats': {'gs_pecas': sum(1 for b in gs if not b.get('osmfill')), 'osm_fill': added, 'grupos': len(grpinfo)}}
json.dump(scene, open(OUT + '/v4_scene.json', 'w'), separators=(',', ':'))
print('views', [(v[0], v[1]) for v in views])
json.dump({k: v for k, v in grpinfo.items() if v['lm'] or v['src'] != 'paleta'}, open(OUT + '/grupos_especiais.json', 'w'), ensure_ascii=False, indent=0)
