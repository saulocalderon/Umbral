# 1brau - Paulista v4: arvores procedurais (glb por especie e variante). Origem na base do tronco, metros, ENU.
import math, random, json, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
import glbtools
from glbtools import Mesh, write_glb
import argparse
_ap = argparse.ArgumentParser(description='Gera as arvores procedurais (glb) por especie e variante.')
_ap.add_argument('--out', default=os.environ.get('UMBRAL_PAULISTA_OUT', os.path.join(HERE, 'out')), help='pasta de saida (grava glb/ e arvores_info.json)')
_a = _ap.parse_args()
def ico(sub=1):
    t = (1 + 5 ** 0.5) / 2
    V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    V = [np.array(v) / np.linalg.norm(v) for v in V]
    for _ in range(sub):
        cache = {}; NF = []
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in cache:
                m = V[a] + V[b]; V.append(m / np.linalg.norm(m)); cache[k] = len(V) - 1
            return cache[k]
        for a, b, c in F:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a); NF += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        F = NF
    return np.array(V), F
IV, IF = ico(1)
def G(p): return (p[0], p[2], -p[1])   # ENU -> glTF
def clump(m, c, r, sz, col, code, rng):
    base = len(m.P)
    for v in IV:
        k = 1.0 + rng.uniform(-0.18, 0.18)
        p = (c[0] + v[0] * r * k, c[1] + v[1] * r * k, c[2] + v[2] * r * k * sz)
        m.P.append(G(p)); n = (v[0], v[1], v[2] / max(sz, 0.3)); m.N.append(G(n))
        sh = rng.uniform(0.82, 1.12) * (0.85 + 0.25 * (v[2] * 0.5 + 0.5))
        m.C.append([col[0] * sh, col[1] * sh, col[2] * sh, code]); m.U0.append((0, 0)); m.U1.append((0, 0))
    for a, b, cc in IF: m.I += [base + a, base + b, base + cc]
def cyl(m, a, b, r0, r1, col, code, sides=7):
    a = np.array(a, float); b = np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L
    up = np.array([0, 0, 1.0]) if abs(d[2]) < 0.95 else np.array([1.0, 0, 0])
    u = np.cross(d, up); u /= np.linalg.norm(u); w = np.cross(d, u)
    base = len(m.P)
    for i in range(sides + 1):
        t = 2 * math.pi * i / sides; n = u * math.cos(t) + w * math.sin(t)
        for p, r in ((a, r0), (b, r1)):
            m.P.append(G(p + n * r)); m.N.append(G(n)); m.C.append(list(col) + [code]); m.U0.append((0, 0)); m.U1.append((0, 0))
    for i in range(sides):
        q = base + 2 * i; m.I += [q, q + 2, q + 3, q, q + 3, q + 1]
def frond(m, top, ang, L, col, code, droop=0.9, width=0.9):
    pts = []; n = 6
    for i in range(n + 1):
        t = i / n; d = L * t
        z = top[2] + 0.6 * d - droop * d * d / L * 1.6
        pts.append((top[0] + math.cos(ang) * d, top[1] + math.sin(ang) * d, z))
    side = (-math.sin(ang), math.cos(ang), 0)
    for flip in (0, 1):
        base = len(m.P)
        for i, p in enumerate(pts):
            wd = width * math.sin(math.pi * min(0.95, i / n + 0.08))
            for s in (-1, 1):
                q = (p[0] + side[0] * wd * s, p[1] + side[1] * wd * s, p[2] - 0.15 * abs(s) * wd)
                m.P.append(G(q)); m.N.append(G((0, 0, 1 if flip == 0 else -1))); m.C.append(list(col) + [code]); m.U0.append((0, 0)); m.U1.append((0, 0))
        for i in range(n):
            a = base + 2 * i
            tri = [a, a + 1, a + 3, a, a + 3, a + 2]
            if flip: tri = [tri[0], tri[2], tri[1], tri[3], tri[5], tri[4]]
            m.I += tri
def lin(h):
    h = h.lstrip('#'); return [((int(h[i:i + 2], 16) / 255.0) / 12.92 if int(h[i:i + 2], 16) / 255.0 <= 0.04045 else (((int(h[i:i + 2], 16) / 255.0) + 0.055) / 1.055) ** 2.4) for i in (0, 2, 4)]
BARK = lin('#4a3b2e'); BARK2 = lin('#6b6258')
LEAF = 0.25
SPEC = {
 'tipuana':     dict(H=14.0, trunk=5.0, cz=(8.5, 11.8), rad=6.8, n=13, r=(2.4, 3.3), sz=0.55, col=['#4c6d2c', '#587a33', '#43632a'], br=5),
 'sibipiruna':  dict(H=11.0, trunk=3.6, cz=(6.0, 9.2), rad=4.2, n=10, r=(2.0, 2.7), sz=0.8, col=['#5f8b36', '#6c9640', '#557f30'], br=4),
 'ipe_amarelo': dict(H=9.0, trunk=3.4, cz=(5.6, 8.2), rad=3.2, n=7, r=(1.4, 2.0), sz=0.8, col=['#e3b51c', '#d9a514', '#eec84a'], br=4),
 'ipe_roxo':    dict(H=9.0, trunk=3.4, cz=(5.6, 8.2), rad=3.2, n=7, r=(1.4, 2.0), sz=0.8, col=['#c25b98', '#b04f8a', '#d47aae'], br=4),
 'ipe_verde':   dict(H=9.0, trunk=3.4, cz=(5.6, 8.2), rad=3.2, n=7, r=(1.4, 2.0), sz=0.8, col=['#527a32', '#5d8638', '#4a702c'], br=4),
 'pequena':     dict(H=6.0, trunk=1.9, cz=(3.4, 5.0), rad=2.2, n=6, r=(1.3, 1.8), sz=0.85, col=['#3e6a2b', '#477532', '#365f26'], br=3),
 'quaresmeira': dict(H=7.0, trunk=2.4, cz=(4.0, 6.0), rad=2.6, n=7, r=(1.3, 1.8), sz=0.85, col=['#7a4c9e', '#4f7a30', '#8a5aae'], br=3),
 'mata':        dict(H=17.0, trunk=7.0, cz=(9.5, 15.5), rad=4.0, n=12, r=(2.2, 3.0), sz=0.9, col=['#2f5321', '#36602a', '#294a1d'], br=4),
}
def make_tree(name, var):
    rng = random.Random(hash((name, var)) & 0xffff)
    m = Mesh()
    if name == 'palmeira':
        H = 12.0; pts = [(0, 0, 0)]; lean = rng.uniform(-0.6, 0.6)
        for i in range(1, 6):
            t = i / 5; pts.append((lean * t * t * 2, 0.3 * t * t, H * t))
        for a, b in zip(pts, pts[1:]): cyl(m, a, b, 0.26, 0.22, BARK2, 0.75)
        top = pts[-1]; col = lin('#4d7a2a')
        for k in range(13):
            frond(m, top, 2 * math.pi * k / 13 + rng.uniform(-0.15, 0.15), rng.uniform(3.6, 4.6), [c * rng.uniform(0.85, 1.1) for c in col], LEAF, droop=rng.uniform(0.7, 1.1))
        clump(m, (top[0], top[1], top[2] - 0.3), 0.6, 1.2, lin('#5a6a2a'), LEAF, rng)
        return m, H
    S = SPEC[name]
    cols = [lin(c) for c in S['col']]
    top = (rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), S['trunk'])
    cyl(m, (0, 0, 0), top, 0.34 * S['H'] / 12, 0.26 * S['H'] / 12, BARK, 0.75)
    cl = []
    for i in range(S['n']):
        a = 2 * math.pi * (i / S['n']) + rng.uniform(-0.35, 0.35)
        rr = S['rad'] * math.sqrt(rng.uniform(0.15, 1.0))
        z = rng.uniform(*S['cz'])
        if name == 'tipuana': z = S['cz'][0] + (S['cz'][1] - S['cz'][0]) * (1 - (rr / S['rad']) ** 2) * rng.uniform(0.7, 1.0)
        cl.append((math.cos(a) * rr, math.sin(a) * rr, z))
    cl.sort(key=lambda p: -math.hypot(p[0], p[1]))
    for p in cl[:S['br']]:
        tgt = (p[0] * 0.7, p[1] * 0.7, p[2] - 1.0)
        cyl(m, top, tgt, 0.16 * S['H'] / 12, 0.08, BARK, 0.75, 5)
    for p in cl:
        clump(m, p, rng.uniform(*S['r']), S['sz'], rng.choice(cols), LEAF, rng)
    return m, S['H']
OUT = os.path.join(os.path.abspath(_a.out), 'glb'); os.makedirs(OUT, exist_ok=True)
info = {}
for name in ['tipuana', 'sibipiruna', 'ipe_amarelo', 'ipe_roxo', 'ipe_verde', 'pequena', 'palmeira', 'mata', 'quaresmeira']:
    for var in (0, 1):
        m, H = make_tree(name, var)
        nm = 'P4_arv_%s_%d' % (name, var)
        write_glb(OUT + '/' + nm + '.glb', m)
        info[nm] = {'species': name, 'H': H, 'tris': len(m.I) // 3}
json.dump(info, open(os.path.join(os.path.abspath(_a.out), 'arvores_info.json'), 'w'), indent=0)
print({k: v['tris'] for k, v in info.items()})
