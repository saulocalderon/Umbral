import json, struct, os
import numpy as np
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
