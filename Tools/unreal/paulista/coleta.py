# 1brau - Paulista v4: coleta de dados do corredor da Av. Paulista (roda no Windows, onde estao os dados).
# So LEITURA em <dados>\unificada (camada unificada de edificacoes: GeoSampa CC BY-SA 4.0) e no WFS publico
# do GeoSampa (camadas de arvores e de cobertura vegetal). Grava recortes do corredor na pasta de saida.
# Os recortes ficam FORA do Git.
# Uso: python coleta.py --assets C:\UmbralAssets --out <pasta-de-dados-do-corredor>
import os, gzip, json, time, urllib.request, urllib.parse, ssl, re, sys, argparse, zipfile
_ap = argparse.ArgumentParser(description='Recorta o corredor da Paulista da camada unificada e baixa arvores/cobertura vegetal do WFS do GeoSampa.')
_ap.add_argument('--assets', default=os.environ.get('UMBRAL_ASSETS_DIR', r'C:\UmbralAssets'), help='pasta com a camada unificada (subpasta unificada)')
_ap.add_argument('--out', default=os.environ.get('UMBRAL_PAULISTA_DADOS', 'paulista-dados'), help='pasta de saida dos recortes')
_ap.add_argument('--no-zip', action='store_true')
_a = _ap.parse_args()
OUT = os.path.abspath(_a.out); os.makedirs(OUT, exist_ok=True)
BB = (329746.0, 7391834.0, 332533.0, 7394469.0)
T0 = time.time()
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a); print(s, flush=True)
    open(os.path.join(OUT, 'coleta.log'), 'a', encoding='utf-8').write(s + '\n')
WANT = ('se.geojsonl.gz', 'pinheiros.geojsonl.gz', 'vila-mariana.geojsonl.gz')
cands = {}
for root, dirs, files in os.walk(_a.assets):
    dirs[:] = [d for d in dirs if d.lower() not in ('cc0', 'textures', 'hdri')]
    for f in files:
        if f in WANT:
            cands.setdefault(root, []).append((f, os.path.getsize(os.path.join(root, f))))
for k, v in cands.items(): log('candidato', k, v)
def score(p):
    pl = p.lower(); return (('unific' in pl) * 10 + ('corrig' in pl) * 2 - ('mapa-sp' in pl) * 3, len(cands[p]))
best = sorted(cands, key=score, reverse=True)
src = best[0] if best else None
log('fonte escolhida', src)
def inbb(c):
    while isinstance(c[0], list): c = c[0]
    return BB[0] <= c[0] <= BB[2] and BB[1] <= c[1] <= BB[3]
n = 0
if src:
    with gzip.open(os.path.join(OUT, 'predios_paulista.geojsonl.gz'), 'wt', encoding='utf-8') as fo:
        for f, sz in cands[src]:
            k = 0
            with gzip.open(os.path.join(src, f), 'rt', encoding='utf-8') as fh:
                for line in fh:
                    k += 1
                    try:
                        ft = json.loads(line)
                        if inbb(ft['geometry']['coordinates']):
                            fo.write(line if line.endswith('\n') else line + '\n'); n += 1
                    except Exception:
                        pass
            log(f, 'linhas', k, 'no corredor ate agora', n)
            if k > 0 and n == 0: log('amostra', line[:400])
log('predios no corredor', n)
WFS = 'https://wfs.geosampa.prefeitura.sp.gov.br/geoserver/geoportal/wfs'
UA = 'Umbral-mapeamento/0.1 (+https://github.com/saulocalderon/Umbral)'
def get(params, to=150):
    url = WFS + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=to) as r: return r.read()
try:
    caps = get({'service': 'WFS', 'version': '2.0.0', 'request': 'GetCapabilities'}).decode('utf-8', 'ignore')
    open(os.path.join(OUT, 'wfs_caps.xml'), 'w', encoding='utf-8').write(caps)
    names = re.findall(r'<(?:wfs:)?Name>([^<]+)</(?:wfs:)?Name>', caps)
    log('camadas WFS', len(names))
    hits = [x for x in names if re.search(r'arvor|arbor|veget|copa|manejo|plantio|bosque|verde', x, re.I)]
    log('camadas de arvore/vegetacao', hits)
    for nm in hits[:6]:
        if time.time() - T0 > 480: log('tempo'); break
        try:
            d = get({'service': 'WFS', 'version': '2.0.0', 'request': 'GetFeature', 'typeNames': nm, 'outputFormat': 'application/json',
                     'count': '30000', 'bbox': '%f,%f,%f,%f,EPSG:31983' % BB, 'srsName': 'EPSG:31983'})
            fn = os.path.join(OUT, 'wfs_' + re.sub(r'[^A-Za-z0-9]+', '_', nm) + '.json')
            open(fn, 'wb').write(d)
            try: cnt = len(json.loads(d).get('features', []))
            except Exception: cnt = -1
            log('  ', nm, len(d), 'bytes', cnt, 'feicoes')
        except Exception as e:
            log('  erro', nm, str(e)[:150])
    if n == 0 and time.time() - T0 < 480:
        d = get({'service': 'WFS', 'version': '2.0.0', 'request': 'GetFeature', 'typeNames': 'geoportal:edificacao', 'outputFormat': 'application/json',
                 'count': '30000', 'bbox': '%f,%f,%f,%f,EPSG:31983' % BB, 'srsName': 'EPSG:31983'})
        open(os.path.join(OUT, 'wfs_edificacao.json'), 'wb').write(d); log('edificacao direto', len(d))
except Exception as e:
    log('WFS erro', str(e)[:200])
if not _a.no_zip:
    zp = OUT.rstrip('/\\') + '.zip'
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in os.listdir(OUT): z.write(os.path.join(OUT, f), f)
    log('zip pronto', os.path.getsize(zp), 'em %.0fs' % (time.time() - T0))
