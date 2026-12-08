# 1brau - Paulista: baixa do OpenStreetMap (Overpass API) os dados do corredor da Av. Paulista.
# Dados: (c) colaboradores do OpenStreetMap, licenca ODbL 1.0. Os arquivos baixados ficam FORA do Git.
#
# Gera em --out:
#   eixo_paulista.json     eixo da Av. Paulista (todos os sentidos)
#   osm-tiles/tNN.json     blocos (~350 m) ao longo do eixo: predios, ruas, parques
#   osm_extra.json         arvores (natural=tree / tree_row) e enderecos/marcos (McDonald's, FIESP)
# Blocos ja baixados sao pulados; rode de novo para repetir os que falharam.
#
# Uso: python fetch_osm_tiles.py --out <pasta-de-dados>
import argparse, json, math, os, time, urllib.parse, urllib.request

URLS = ['https://maps.mail.ru/osm/tools/overpass/api/interpreter', 'https://overpass.kumi.systems/api/interpreter']
UA = 'Umbral-mapeamento/0.1 (+https://github.com/saulocalderon/Umbral)'
CORR = (-23.5760, -46.6700, -23.5500, -46.6380)   # Consolacao .. Paraiso, com folga

Q_EIXO = '''[out:json][timeout:60];
way["name"="Avenida Paulista"]["highway"](%s);
out geom;'''
Q_TILE = '''[out:json][timeout:90];
(
 way["building"]{bb};
 relation["building"]{bb};
 way["highway"~"^(trunk|primary|secondary|tertiary|residential|unclassified|living_street|service)$"]["tunnel"!="yes"]["layer"!~"^-"]{bb};
 way["leisure"~"park|garden"]{bb};
 relation["leisure"~"park|garden"]{bb};
 way["barrier"="median"]{bb};
);
out body geom;'''
Q_EXTRA = '''[out:json][timeout:120];
(
 node["natural"="tree"](%s);
 way["natural"="tree_row"](%s);
 nwr["brand"~"McDonald",i](%s);
 nwr["name"~"McDonald",i](%s);
 nwr["name"~"FIESP|Fiesp|Federação das Indústrias|SESI|CIESP",i](%s);
 nwr["addr:housenumber"~"^(1313|1000)$"]["addr:street"="Avenida Paulista"];
);
out body geom;'''

ap = argparse.ArgumentParser(description='Baixa do OpenStreetMap (Overpass) o eixo, os blocos do corredor e os extras da Av. Paulista.')
ap.add_argument('--out', default=os.environ.get('UMBRAL_PAULISTA_DADOS', 'dados-paulista'))
ap.add_argument('--extra', action='store_true', help='baixa tambem osm_extra.json')
ap.add_argument('--tries', type=int, default=4)
a = ap.parse_args()
os.makedirs(os.path.join(a.out, 'osm-tiles'), exist_ok=True)
bb_corr = ','.join('%.4f' % v for v in CORR)

def fetch(q, fn):
    for attempt in range(a.tries):
        u = URLS[attempt % 2] if attempt > 1 else URLS[0]
        try:
            req = urllib.request.Request(u, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': UA})
            t = urllib.request.urlopen(req, timeout=150).read().decode('utf-8', 'ignore')
            if '"elements"' in t:
                json.loads(t)
                open(fn, 'w', encoding='utf-8').write(t)
                return True
        except Exception as e:
            print('  erro', u, str(e)[:100], flush=True)
        time.sleep(3)
    return False

eixo = os.path.join(a.out, 'eixo_paulista.json')
if not (os.path.exists(eixo) and os.path.getsize(eixo) > 500):
    print('eixo:', 'ok' if fetch(Q_EIXO % bb_corr, eixo) else 'FALHOU')
d = json.load(open(eixo))['elements']
pts = [(p['lat'], p['lon']) for e in d for p in e['geometry']]
lat0, lon0 = -23.5614859, -46.6559735
R = 6378137.0
def xy(la, lo):
    return ((lo - lon0) * math.pi / 180 * R * math.cos(lat0 * math.pi / 180), (la - lat0) * math.pi / 180 * R)
P = [xy(*p) for p in pts]
step = 0.0032
la_min = min(p[0] for p in pts) - 0.003; la_max = max(p[0] for p in pts) + 0.003
lo_min = min(p[1] for p in pts) - 0.003; lo_max = max(p[1] for p in pts) + 0.003
tiles = []
la = la_min
while la < la_max:
    lo = lo_min
    while lo < lo_max:
        cx, cy = xy(la + step / 2, lo + step / 2)
        if min(math.hypot(cx - x, cy - y) for x, y in P) < 450:
            tiles.append((la, lo))
        lo += step
    la += step
print(len(tiles), 'blocos')
for i, (la, lo) in enumerate(tiles):
    fn = os.path.join(a.out, 'osm-tiles', 't%02d.json' % i)
    if os.path.exists(fn) and os.path.getsize(fn) > 500:
        continue
    bb = '(%.5f,%.5f,%.5f,%.5f)' % (la, lo, la + step, lo + step)
    ok = fetch(Q_TILE.replace('{bb}', bb), fn)
    print(i, bb, 'ok' if ok else 'FALHOU', flush=True)
if a.extra:
    fn = os.path.join(a.out, 'osm_extra.json')
    if not (os.path.exists(fn) and os.path.getsize(fn) > 500):
        print('extra:', 'ok' if fetch(Q_EXTRA % ((bb_corr,) * 5), fn) else 'FALHOU')
