# 1brau - Av. Paulista inteira (v3): volumes simples + MASP detalhado. Antes: MASP v2 passe de acabamento (Lumen, materiais procedurais, geometria detalhada) + capturas.
# Roda dentro do UnrealEditor pelo dispatcher init_unreal.py (por flag).
# So materiais procedurais (HLSL proprio). Nada de Fab/Megascans/Epic assets.
import unreal, json, math, os, re, time, random, traceback, zipfile, struct, zlib, glob, shutil, ctypes
from ctypes import wintypes

# Pasta de trabalho (fora do repositorio): variavel de ambiente UMBRAL_MASP_DIR (o dispatcher e o
# run_paulista.ps1 definem), ou <pasta do projeto>/../masp-teste.
def _resolve_base():
    env = os.environ.get('UMBRAL_MASP_DIR', '').strip().strip('"')
    if env:
        return os.path.abspath(env).replace('\\', '/')
    try:
        proj = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
        return os.path.abspath(os.path.join(proj, '..', 'masp-teste')).replace('\\', '/')
    except Exception:
        return os.path.abspath('masp-teste').replace('\\', '/')
BASE = _resolve_base()
MODE = globals().get('MODE', 'full') or 'full'      # 'full' ou 'safe' (sem Lumen, depois de crash)
T0 = time.time()
try:
    OUT = open(BASE + '/v3_out.txt').read().strip().replace('\\', '/')
except Exception:
    OUT = BASE + '/v3out_' + time.strftime('%H%M%S')
os.makedirs(OUT, exist_ok=True)

def log(*a):
    msg = ' '.join(str(x) for x in a)
    try:
        unreal.log('[PAULISTA] ' + msg)
    except Exception:
        pass
    with open(OUT + '/log.txt', 'a', encoding='utf-8') as f:
        f.write(time.strftime('%H:%M:%S ') + msg + '\n')

log('v3 iniciado, modo', MODE, 'saida', OUT)

# ------------------------------------------------------------------ cena do MASP detalhado (scene.json do teste do MASP, ODbL)
# Ordem: <pasta de trabalho>/scene.json (do teste do MASP, Tools/unreal/masp-teste/prep_scene.py); sem ele o script para.
def load_masp_scene():
    p = os.path.join(BASE, 'scene.json')
    if os.path.isfile(p):
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    return None
SCENE = load_masp_scene()
PS = json.load(open(BASE + '/v3_scene.json'))
if SCENE is None:
    if 'masp' not in PS:
        raise RuntimeError('scene.json do MASP nao encontrado em %s - rode prep_scene.py (Tools/unreal/masp-teste) antes' % BASE)
    SCENE = {'masp': PS['masp'], 'buildings': [], 'roads': [], 'parks': [], 'trees': []}
log('corredor: %d boxes de predio, %d ruas, %d parques, %d arvores, %d vistas' % (len(PS['b']), len(PS['roads']), len(PS['parks']), len(PS['trees']), len(PS['views'])))
log('cena MASP: %d predios, %d ruas, %d parques, %d arvores' % (len(SCENE['buildings']), len(SCENE['roads']), len(SCENE['parks']), len(SCENE['trees'])))

asub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lsub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
esub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assub = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
MEL = unreal.MaterialEditingLibrary
CUBE = unreal.load_asset('/Engine/BasicShapes/Cube.Cube')
CYL = unreal.load_asset('/Engine/BasicShapes/Cylinder.Cylinder')
SPH = unreal.load_asset('/Engine/BasicShapes/Sphere.Sphere')

def uniq_asset(path):
    p = path
    while assub.does_asset_exist(p):
        p += '_x'
    return p
LEVEL = uniq_asset('/Game/Umbral/Testes/L_Paulista')
MATDIR = '/Game/Umbral/Testes/Paulista_mats'
k = 0
while assub.does_directory_exist(MATDIR):
    k += 1; MATDIR = '/Game/Umbral/Testes/MASP_v2_%d' % k
log('nivel', LEVEL, 'materiais', MATDIR)

def setp(obj, name, val):
    try:
        obj.set_editor_property(name, val)
        return True
    except Exception as e:
        log('  prop falhou', name, str(e)[:90])
        return False

def cv(cmd):
    try:
        unreal.SystemLibrary.execute_console_command(esub.get_editor_world(), cmd)
    except Exception as e:
        log('cvar', cmd, e)

def lin(h):
    h = h.lstrip('#'); out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return out

# ------------------------------------------------------------------ materiais procedurais
MATS = {}
MP = unreal.MaterialProperty
def newmat(name):
    m = tools.create_asset(name, MATDIR, unreal.Material, unreal.MaterialFactoryNew())
    MATS[name] = m
    return m

def const3(m, rgb, x=-600, y=0):
    c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, x, y)
    c.set_editor_property('constant', unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    return c

def const1(m, v, x=-600, y=0):
    c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, x, y)
    c.set_editor_property('r', v)
    return c

def finish(m):
    MEL.recompile_material(m)

def simple_mat(name, hexcol, rough=0.8, metal=0.0, spec=0.5):
    m = newmat(name)
    MEL.connect_material_property(const3(m, lin(hexcol), -600, 0), '', MP.MP_BASE_COLOR)
    MEL.connect_material_property(const1(m, rough, -600, 150), '', MP.MP_ROUGHNESS)
    MEL.connect_material_property(const1(m, metal, -600, 250), '', MP.MP_METALLIC)
    MEL.connect_material_property(const1(m, spec, -600, 350), '', MP.MP_SPECULAR)
    finish(m)
    return m

def custom(m, code, out_type, input_names, x=-300, y=0):
    c = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, x, y)
    c.set_editor_property('code', code)
    c.set_editor_property('output_type', out_type)
    ins = []
    for nm in input_names:
        ci = unreal.CustomInput()
        ci.set_editor_property('input_name', nm)
        ins.append(ci)
    c.set_editor_property('inputs', ins)
    return c

F1 = unreal.CustomMaterialOutputType.CMOT_FLOAT1
F3 = unreal.CustomMaterialOutputType.CMOT_FLOAT3

def proc_mat(name, color_code, rough_code, metal=0.0, metal_code=None, params=(), spec=0.5, use_normal=True):
    """params: tuplas (NomeParametro, valor_padrao). Entradas do HLSL: WP, Nrm + parametros."""
    m = newmat(name)
    wp = MEL.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -900, 0)
    nr = MEL.create_material_expression(m, unreal.MaterialExpressionPixelNormalWS, -900, 120)
    pnodes = []
    for i, (pn, dv) in enumerate(params):
        sp = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, 260 + 100 * i)
        sp.set_editor_property('parameter_name', pn)
        sp.set_editor_property('default_value', dv)
        pnodes.append((pn, sp))
    names = ['WP', 'Nrm'] + [p[0] for p in pnodes]
    def wire(node):
        ok = MEL.connect_material_expressions(wp, '', node, 'WP')
        ok2 = MEL.connect_material_expressions(nr, '', node, 'Nrm')
        for pn, sp in pnodes:
            MEL.connect_material_expressions(sp, '', node, pn)
        if not (ok and ok2):
            log('  conexao custom falhou', name, ok, ok2)
    cc = custom(m, color_code, F3, names, -400, 0); wire(cc)
    MEL.connect_material_property(cc, '', MP.MP_BASE_COLOR)
    rc = custom(m, rough_code, F1, names, -400, 200); wire(rc)
    MEL.connect_material_property(rc, '', MP.MP_ROUGHNESS)
    if metal_code:
        mc = custom(m, metal_code, F1, names, -400, 400); wire(mc)
        MEL.connect_material_property(mc, '', MP.MP_METALLIC)
    else:
        MEL.connect_material_property(const1(m, metal, -400, 400), '', MP.MP_METALLIC)
    MEL.connect_material_property(const1(m, spec, -400, 520), '', MP.MP_SPECULAR)
    finish(m)
    return m

COMMON = """
float3 Pw = WP * @SC@;
float m1 = (sin(Pw.x*0.031 + sin(Pw.z*0.017)*2.0) + sin(Pw.y*0.027 + sin(Pw.x*0.013)*2.0) + sin(Pw.z*0.045 + Pw.x*0.021)) / 3.0 * 0.5 + 0.5;
float m2 = sin(Pw.x*0.37 + Pw.y*0.29) * sin(Pw.z*0.41 + Pw.y*0.33) * 0.5 + 0.5;
"""
BOARDS = COMMON + """
float horiz = step(0.7, abs(Nrm.z));
float sb = lerp(WP.z, (WP.x + WP.y) * 0.7071, horiz) / @BOARD@;
float bid = floor(sb);
float fb = frac(sb);
float groove = 1.0 - smoothstep(0.0, 0.05, fb) * smoothstep(0.0, 0.05, 1.0 - fb);
float tint = frac(sin(bid * 12.9898 + 3.1) * 43758.5453);
"""
def pre(tpl, sc='1.0', board='22.0'):
    return tpl.replace('@SC@', sc).replace('@BOARD@', board)

CONCRETO_COR = pre(BOARDS) + """
float3 col = float3(0.27, 0.265, 0.255) * (0.82 + 0.28 * m1) * (0.94 + 0.1 * tint) * (0.96 + 0.08 * m2);
col *= 1.0 - 0.35 * groove;
float stain = saturate((m1 - 0.45) * 2.0) * saturate(1.0 - WP.z / 2500.0) * (1.0 - horiz);
col = lerp(col, col * float3(0.55, 0.52, 0.48), stain * 0.6);
return col;"""
CONCRETO_RUG = pre(BOARDS) + "return saturate(0.78 + 0.15 * m2 - 0.2 * groove + 0.1 * tint);"

VERMELHO_COR = pre(BOARDS, '1.0', '45.0') + """
float3 col = float3(0.48, 0.012, 0.018) * (0.8 + 0.35 * m1);
col *= 1.0 - 0.18 * groove;
float streak = saturate(0.5 + 0.5 * sin(WP.x * 0.9 + WP.y * 0.8 + sin(WP.z * 0.05) * 1.5)) * saturate(0.5 + (m1 - 0.5) * 2.0);
float grime = streak * saturate(1.3 - WP.z / 3000.0) * (1.0 - horiz * 0.5);
col = lerp(col, float3(0.07, 0.035, 0.03), grime * 0.55);
col = lerp(col, float3(0.5, 0.12, 0.11), saturate((m2 - 0.8) * 4.0) * 0.35);
return col;"""
VERMELHO_RUG = pre(BOARDS, '1.0', '45.0') + """
float streak = saturate(0.5 + 0.5 * sin(WP.x * 0.9 + WP.y * 0.8 + sin(WP.z * 0.05) * 1.5)) * saturate(0.5 + (m1 - 0.5) * 2.0);
float grime = streak * saturate(1.3 - WP.z / 3000.0);
return saturate(0.5 + 0.3 * m2 + 0.2 * grime);"""

ASFALTO_BASE = pre(COMMON, '1.0') + """
float grain = frac(sin(dot(floor(WP.xy * 0.5), float2(12.9898, 78.233))) * 43758.5453);
float3 col = float3(0.035, 0.036, 0.038) * (0.8 + 0.5 * m1) * (0.9 + 0.2 * grain);
col = lerp(col, float3(0.02, 0.02, 0.021), saturate((m2 - 0.7) * 3.0));
"""
ASFALTO_COR = ASFALTO_BASE + "return col;"
ASFALTO_RUG = pre(COMMON, '1.0') + "return saturate(0.82 + 0.12 * m2 - 0.1 * m1);"
ASFALTO_PAUL_COR = ASFALTO_BASE + """
float2 T = float2(cos(Yaw), sin(Yaw));
float2 Nn = float2(-sin(Yaw), cos(Yaw));
float c = (dot(WP.xy, Nn) - Center) / Width;
float s = dot(WP.xy, T);
float dash = step(frac(s / 1000.0), 0.42);
float ln = max(max(1.0 - smoothstep(0.0, 0.0045, abs(c + 0.25)), 1.0 - smoothstep(0.0, 0.0045, abs(c))), 1.0 - smoothstep(0.0, 0.0045, abs(c - 0.25)));
float wear = 0.55 + 0.45 * step(0.35, frac(sin(floor(s / 37.0) * 91.7) * 4375.5));
col = lerp(col, float3(0.6, 0.6, 0.58), ln * dash * wear);
return col;"""

PAVIM_COR = pre(COMMON, '1.0') + """
float2 T = float2(cos(Yaw), sin(Yaw));
float2 Nn = float2(-sin(Yaw), cos(Yaw));
float2 g = float2(dot(WP.xy, T), dot(WP.xy, Nn)) / 150.0;
float2 fr = frac(g);
float2 id = floor(g);
float joint = 1.0 - smoothstep(0.0, 0.012, fr.x) * smoothstep(0.0, 0.012, 1.0 - fr.x) * smoothstep(0.0, 0.012, fr.y) * smoothstep(0.0, 0.012, 1.0 - fr.y);
float tint = frac(sin(dot(id, float2(12.9898, 78.233))) * 43758.5453);
float3 col = float3(0.30, 0.29, 0.27) * (0.85 + 0.3 * tint) * (0.85 + 0.3 * m1);
col = lerp(col, col * 0.35, joint);
return col;"""
PAVIM_RUG = pre(COMMON, '1.0') + """
float2 T = float2(cos(Yaw), sin(Yaw));
float2 Nn = float2(-sin(Yaw), cos(Yaw));
float2 g = float2(dot(WP.xy, T), dot(WP.xy, Nn)) / 150.0;
float2 fr = frac(g);
float2 id = floor(g);
float joint = 1.0 - smoothstep(0.0, 0.012, fr.x) * smoothstep(0.0, 0.012, 1.0 - fr.x) * smoothstep(0.0, 0.012, fr.y) * smoothstep(0.0, 0.012, 1.0 - fr.y);
float tint = frac(sin(dot(id, float2(12.9898, 78.233))) * 43758.5453);
return saturate(0.72 + 0.2 * tint - 0.25 * joint);"""

GRAMA_COR = pre(COMMON, '1.5') + "return lerp(float3(0.05, 0.12, 0.03), float3(0.11, 0.18, 0.05), m1) * (0.8 + 0.4 * m2);"
GRAMA_RUG = "return 0.95;"
FOLHA_COR = pre(COMMON, '3.0') + "return lerp(float3(0.02, 0.07, 0.02), float3(0.08, 0.17, 0.04), saturate(m1 * 1.3)) * (0.7 + 0.6 * m2);"
FOLHA_RUG = "return 0.8;"

FACHADA_PRE = """
float3 Tdir = float3(cos(Yaw), sin(Yaw), 0.0);
float3 Ndir = float3(-sin(Yaw), cos(Yaw), 0.0);
float onT = step(0.5, abs(dot(Nrm, Tdir)));
float u = lerp(dot(WP, Tdir), dot(WP, Ndir), onT);
float roof = step(0.7, abs(Nrm.z));
float winW = 210.0 + 60.0 * frac(Seed * 3.7);
float floorH = 310.0 + 40.0 * frac(Seed * 5.3);
float fu = frac(u / winW);
float fz = frac(WP.z / floorH);
float idu = floor(u / winW);
float idz = floor(WP.z / floorH);
float rnd = frac(sin(idu * 12.9898 + idz * 78.233 + Seed * 37.719) * 43758.5453);
float ww = 0.62 + 0.18 * frac(Seed * 1.7);
float edge = (1.0 - ww) * 0.5;
float win = step(edge, fu) * step(fu, 1.0 - edge) * step(0.28, fz) * step(fz, 0.86) * (1.0 - roof);
"""
FACHADA_COR = FACHADA_PRE + """
float s = frac(Seed * 0.61803);
float3 wall = float3(0.5, 0.47, 0.43) + (float3(frac(s * 7.1), frac(s * 3.3), frac(s * 5.7)) - 0.5) * 0.3;
wall = lerp(float3(dot(wall, float3(0.33, 0.33, 0.34)), dot(wall, float3(0.33, 0.33, 0.34)), dot(wall, float3(0.33, 0.33, 0.34))), wall, 0.45);
wall *= 0.55;
wall *= 1.0 - 0.15 * step(fz, 0.1);
float3 gl = lerp(float3(0.03, 0.05, 0.06), float3(0.12, 0.2, 0.24), rnd);
float3 col = lerp(wall, gl, win);
return lerp(col, float3(0.09, 0.09, 0.09), roof);"""
FACHADA_RUG = FACHADA_PRE + "return lerp(lerp(0.85, 0.08, win), 0.9, roof);"
FACHADA_MET = FACHADA_PRE + "return win * 0.7;"

FALLBACK = {'M2_Concreto_Forma': '#6E6C68', 'M2_Vermelho': '#B81D24', 'M2_Asfalto': '#2E2F31', 'M2_Asfalto_Paulista': '#2E2F31',
            'M2_Pavimento': '#8A867E', 'M2_Grama': '#4B6A32', 'M2_Folhagem': '#2D5126', 'M2_Fachada': '#BCB7AD', 'M2_Vidro': '#2B3740'}
def safe(name, fn, *a, **k):
    try:
        return fn(name, *a, **k)
    except Exception:
        log('MATERIAL FALHOU', name, traceback.format_exc()[-400:])
        MATS[name] = simple_mat(name + '_fb', FALLBACK.get(name, '#888888'), 0.8)
        return MATS[name]

def build_materials():
    simple_mat('M2_Caixilho', '#17181A', 0.45, 0.7)
    simple_mat('M2_Tronco', '#4A3B2C', 0.95)
    simple_mat('M2_Poste', '#2A2B2D', 0.45, 0.8)
    simple_mat('M2_Luminaria', '#C9C2A8', 0.5, 0.2)
    safe('M2_Concreto_Forma', proc_mat, CONCRETO_COR, CONCRETO_RUG)
    safe('M2_Vermelho', proc_mat, VERMELHO_COR, VERMELHO_RUG)
    safe('M2_Asfalto', proc_mat, ASFALTO_COR, ASFALTO_RUG)
    safe('M2_Asfalto_Paulista', proc_mat, ASFALTO_PAUL_COR, ASFALTO_RUG, params=(('Yaw', 0.0), ('Center', 0.0), ('Width', 1350.0)))
    safe('M2_Pavimento', proc_mat, PAVIM_COR, PAVIM_RUG, params=(('Yaw', 0.0),))
    safe('M2_Grama', proc_mat, GRAMA_COR, GRAMA_RUG)
    safe('M2_Folhagem', proc_mat, FOLHA_COR, FOLHA_RUG)
    safe('M2_Fachada', proc_mat, FACHADA_COR, FACHADA_RUG, metal_code=FACHADA_MET, params=(('Yaw', 0.0), ('Seed', 1.0)))
    # vidro refletivo (espelhado, azul-esverdeado) com dither para enxergar o interior
    m = newmat('M2_Vidro')
    MEL.connect_material_property(const3(m, [0.12, 0.20, 0.23], -600, 0), '', MP.MP_BASE_COLOR)
    MEL.connect_material_property(const1(m, 0.03, -600, 150), '', MP.MP_ROUGHNESS)
    MEL.connect_material_property(const1(m, 0.85, -600, 250), '', MP.MP_METALLIC)
    MEL.connect_material_property(const1(m, 0.5, -600, 350), '', MP.MP_SPECULAR)
    try:
        d = MEL.create_material_expression(m, unreal.MaterialExpressionDitherTemporalAA, -600, 500)
        a = const1(m, 0.62, -800, 500)
        ok = MEL.connect_material_expressions(a, '', d, '')
        m.set_editor_property('blend_mode', unreal.BlendMode.BM_MASKED)
        MEL.connect_material_property(d, '', MP.MP_OPACITY_MASK)
        log('vidro dither ok', ok)
    except Exception as e:
        log('vidro dither falhou, fica opaco:', e)
        try: m.set_editor_property('blend_mode', unreal.BlendMode.BM_OPAQUE)
        except Exception: pass
    finish(m)
    log('materiais base criados:', len(MATS))

MICS = {}
PAV = []
def make_mic(name, parent, scalars):
    mic = tools.create_asset(name, MATDIR + '/MI', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mic, parent)
    for k_, v_ in scalars.items():
        MEL.set_material_instance_scalar_parameter_value(mic, k_, float(v_))
    MEL.update_material_instance(mic)
    return mic

# ------------------------------------------------------------------ geometria
def V(x, y, z):
    return unreal.Vector(x * 100.0, -y * 100.0, z * 100.0)

N = [0]
def box(cx, cy, z0, sx, sy, sz, yaw_enu, mat, label=None, folder='Cidade', mesh=None):
    a = asub.spawn_actor_from_object(mesh or CUBE, V(cx, cy, z0 + sz / 2.0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=-yaw_enu))
    a.set_actor_scale3d(unreal.Vector(max(sx, 0.01), max(sy, 0.01), max(sz, 0.01)))
    a.static_mesh_component.set_material(0, mat)
    if label: a.set_actor_label(label)
    a.set_folder_path(folder)
    N[0] += 1
    return a

MS = SCENE['masp']
_a = math.radians(MS['yaw_enu'])
U_ = (math.cos(_a), math.sin(_a)); W_ = (-math.sin(_a), math.cos(_a)); C_ = (MS['cx'], MS['cy'])
_d = (MS['paulista_pt'][0] - C_[0], MS['paulista_pt'][1] - C_[1])
S_ = 1.0 if _d[0] * W_[0] + _d[1] * W_[1] > 0 else -1.0
YAW_MASP = MS['yaw_enu']
def P(u, v):
    return (C_[0] + u * U_[0] + v * W_[0], C_[1] + u * U_[1] + v * W_[1])
def Q(u, v, z):          # v>0 = lado da Av. Paulista
    x, y = P(u, v * S_); return (x, y, z)
def mb(u, v, z0, su, sv, sz, mat, label=None, folder='MASP', mesh=None):
    x, y = P(u, v)
    return box(x, y, z0, su, sv, sz, YAW_MASP, mat, label, folder, mesh)


# ------------------------------------------------------------------ instancias (ISM) por celula espacial
GROUPS = {}
ISMOK = [True]
CELL = 400.0
def inst(matname, mesh, cx, cy, z0, sx, sy, sz, yaw, folder):
    key = (matname, id(mesh), int(cx // CELL), int(cy // CELL), folder)
    g = GROUPS.get(key)
    if g is None:
        g = GROUPS[key] = {'mat': MATS[matname], 'mesh': mesh, 'folder': folder, 'name': matname, 't': []}
    g['t'].append((cx, cy, z0, sx, sy, sz, yaw))

def mk_tf(t):
    cx, cy, z0, sx, sy, sz, yaw = t
    return unreal.Transform(location=V(cx, cy, z0 + sz / 2.0), rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=-yaw),
                            scale=unreal.Vector(max(sx, 0.01), max(sy, 0.01), max(sz, 0.01)))

def flush_group(key, g):
    ts = g['t']
    comp = None; a = None
    if ISMOK[0]:
        try:
            try:
                a = asub.spawn_actor_from_class(unreal.InstancedStaticMeshActor, unreal.Vector(0, 0, 0))
                comp = a.get_component_by_class(unreal.InstancedStaticMeshComponent)
            except Exception as e:
                log('ISMActor falhou', str(e)[:100]); comp = None
            if comp is None:
                a = asub.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0))
                comp = a.add_component_by_class(unreal.InstancedStaticMeshComponent, False, unreal.Transform(), False)
            comp.set_static_mesh(g['mesh']); comp.set_material(0, g['mat'])
            tfs = [mk_tf(t) for t in ts]
            try:
                comp.add_instances(tfs, False)
            except Exception as e:
                log('add_instances', str(e)[:100], '-> um por um')
                for tf in tfs: comp.add_instance(tf, False)
            c = comp.get_instance_count()
            if c < len(ts): raise RuntimeError('instancias %d/%d' % (c, len(ts)))
            a.set_actor_label('ISM_%s_%d' % (g['name'], len(ts))); a.set_folder_path(g['folder'])
            N[0] += len(ts)
            return
        except Exception as e:
            log('ISM falhou, caindo para atores:', str(e)[:160])
            ISMOK[0] = False
            try:
                if a is not None: asub.destroy_actor(a)
            except Exception: pass
    for t in ts:
        cx, cy, z0, sx, sy, sz, yaw = t
        box(cx, cy, z0, sx, sy, sz, yaw, g['mat'], None, g['folder'], g['mesh'])

PAL = ['#D9D3C7', '#BFB8AA', '#E6E2DA', '#A9A59C', '#C9B8A6', '#B7A59A', '#9AA4AB', '#7F8B93', '#CFCABD', '#8F8A80']
LMCOL = {'CN': '#EAE4D2', 'FIESP': '#6C8DA8', 'GAZETA': '#AEB6BD', 'ROSAS': '#D8A9A3', 'ITAU': '#C2B59B', 'SC3': '#B9B2A6', 'SCSP': '#B9B2A6', 'MASP2': '#8E8B85', 'TRIANON': '#9DB08B', 'X': '#C9C2B8'}

def build_gen():
    """gerador: cada yield devolve o controle ao editor (evita 'nao respondendo')."""
    t = time.time()
    try:
        lsub.new_level(LEVEL, False)
    except TypeError:
        lsub.new_level(LEVEL)
    log('nivel criado')
    yield
    build_materials()
    for i, c in enumerate(PAL): simple_mat('B%d' % i, c, 0.85)
    for k_, c in LMCOL.items(): simple_mat('LM_' + k_, c, 0.7)
    simple_mat('Calcada', '#B8B4AA', 0.9)
    simple_mat('Chao', '#8C8A83', 0.95)
    simple_mat('Copa1', '#3F6B2E', 0.85)
    simple_mat('Copa2', '#4F7A35', 0.85)
    simple_mat('AntVerm', '#C8201E', 0.6)
    simple_mat('AntBranco', '#F2F2F0', 0.6)
    yield
    M = MATS
    pav = make_mic('MI_Pavimento_MASP', M['M2_Pavimento'], {'Yaw': math.radians(-YAW_MASP)})
    PAV.append(pav)
    yield
    cl = PS['cl']
    cxm = sum(p[0] for p in cl) / len(cl); cym = sum(p[1] for p in cl) / len(cl)
    box(cxm, cym, -1.0, 4600, 3200, 1.0, 0, M['Chao'], 'Chao', 'Cidade')
    for r in PS['parks']:
        cx, cy, sx, sy, a = r
        inst('M2_Grama', CUBE, cx, cy, 0.0, sx + 0.3, sy + 0.3, 0.03, a, 'Cidade/Parques')
    log('parques', len(PS['parks']))
    yield
    cnt = 0
    for r in PS['roads']:
        cx, cy, L, w, a, pa, nm = r
        inst('Calcada', CUBE, cx, cy, 0.0, L, w + 6.0, 0.02, a, 'Cidade/Calcadas')
        inst('M2_Asfalto', CUBE, cx, cy, 0.0, L, w, 0.04, a, 'Cidade/Ruas')
        cnt += 1
        if cnt % 300 == 0: yield
    # canteiro central da Paulista (grama + meio-fio) seguindo o eixo
    for p, q in zip(cl, cl[1:]):
        dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy)
        if L < 1: continue
        ang = math.degrees(math.atan2(dy, dx)); mx_, my_ = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        inst('Calcada', CUBE, mx_, my_, 0.0, L + 1.0, 3.6, 0.14, ang, 'Cidade/Canteiro')
        inst('M2_Grama', CUBE, mx_, my_, 0.0, L + 1.0, 3.0, 0.2, ang, 'Cidade/Canteiro')
    log('ruas', cnt, 'canteiro', len(cl))
    yield
    rng = random.Random(11)
    for i, tr in enumerate(PS['trees']):
        x, y, h, cr = tr
        inst('M2_Tronco', CYL, x, y, 0.0, 0.5, 0.5, h * 0.55, 0, 'Cidade/Arvores')
        cn = 'Copa1' if i % 2 else 'Copa2'
        for j in range(3):
            ox, oy = rng.uniform(-cr * 0.4, cr * 0.4), rng.uniform(-cr * 0.4, cr * 0.4)
            d = cr * rng.uniform(0.8, 1.1)
            inst(cn, SPH, x + ox, y + oy, h * rng.uniform(0.45, 0.65), d, d, d * 0.8, 0, 'Cidade/Arvores')
        if i % 400 == 0: yield
    log('arvores', len(PS['trees']))
    yield
    n = 0
    for b in PS['b']:
        cx, cy, sx, sy, a, h, mh, col, tag = b
        mn = ('LM_' + tag) if (tag and ('LM_' + tag) in M) else 'B%d' % col
        inst(mn, CUBE, cx, cy, mh, sx, sy, max(h - mh, 3.0), a, 'Cidade/Predios')
        n += 1
        if n % 400 == 0: yield
    # antena da Gazeta (listras vermelho/branco)
    gz = [m for m in PS['marks'] if m['tag'] == 'GAZETA']
    if gz:
        m = max(gz, key=lambda q: q['h'])
        for k in range(8):
            inst('AntVerm' if k % 2 == 0 else 'AntBranco', CYL, m['cx'], m['cy'], m['h'] + k * 8.0, 1.2, 1.2, 8.0, 0, 'Cidade/Landmarks')
        log('antena Gazeta em', round(m['cx']), round(m['cy']), 'h', m['h'])
    log('predios (boxes)', n)
    yield
    gl = list(GROUPS.items())
    for k, (key, g) in enumerate(gl):
        flush_group(key, g)
        if k % 6 == 0: yield
    log('ISM: %d grupos, %d instancias/atores, ISM ok=%s' % (len(gl), N[0], ISMOK[0]))
    yield
    for part in build_masp_gen():
        yield
    build_light()
    try:
        ps = asub.spawn_actor_from_class(unreal.PlayerStart, V(*Q(-45, 62, 1.0)))
        ps.set_actor_label('PlayerStart_MASP'); ps.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=-YAW_MASP), False)
    except Exception as e:
        log('playerstart', e)
    yield
    try:
        lsub.save_current_level()
        unreal.EditorAssetLibrary.save_directory(MATDIR, True, True)
    except Exception as e:
        log('save', e)
    log('cena pronta: %d atores/instancias em %.0fs' % (N[0], time.time() - t))

def build_masp_gen():
    M = MATS
    F = 'MASP'
    conc, red, glass, dark = M['M2_Concreto_Forma'], M['M2_Vermelho'], M['M2_Vidro'], M['M2_Caixilho']
    # belvedere (piso da praca) com pavimento em lajes
    front, back = S_ * 16.5, -S_ * 52.0
    mb(0, (front + back) / 2, 0.0, 92, abs(front - back), 0.05, PAV[0], 'MASP_Belvedere')
    mb(0, back, 0.0, 92, 0.3, 1.1, conc, 'MASP_MuretaFundo')
    # 4 pilares 4.0 x 2.5 m (21.25 m acima da praca) sobre plintos
    for su_ in (-1, 1):
        for sv_ in (-1, 1):
            mb(su_ * 37.0, sv_ * 8.75, 0.0, 5.0, 3.4, 0.8, conc, 'MASP_Plinto')
            mb(su_ * 37.0, sv_ * 8.75, 0.0, 4.0, 2.5, 21.25, red, 'MASP_Pilar')
    # 2 vigas de cobertura 2.5 x 3.5 m, 78 m, topo em 24.75 m
    for sv_ in (-1, 1):
        mb(0, sv_ * 8.75, 21.25, 78.0, 2.5, 3.5, red, 'MASP_VigaCobertura')
    # 2 vigas intermediarias 2.5 x 3.5 m (sustentam o 2o pavimento: topo em 14.4 m; entre as faces internas dos pilares)
    for sv_ in (-1, 1):
        mb(0, sv_ * 8.75, 10.9, 68.0, 2.5, 3.5, red, 'MASP_VigaIntermediaria')
    yield
    # lajes: piso do 1o pavimento (caixao perdido), piso do 2o, cobertura
    mb(0, 0, 8.0, 69.6, 29.6, 0.5, conc, 'MASP_Laje1')
    mb(0, 0, 14.0, 69.6, 29.6, 0.45, conc, 'MASP_Laje2')
    mb(0, 0, 20.6, 70.0, 30.0, 0.65, conc, 'MASP_Cobertura')
    # forro em caixotoes sob o vao: nervuras transversais a cada 3.5 m e longitudinais a cada 3.75 m
    u = -35.0 + 1.75
    while u < 35.0:
        mb(u, 0, 7.55, 0.35, 29.6, 0.45, conc, 'MASP_NervuraT')
        u += 3.5
    for k_ in range(-3, 4):
        mb(0, k_ * 3.75, 7.55, 69.6, 0.35, 0.45, conc, 'MASP_NervuraL')
    yield
    # fachadas de vidro (paineis finos) + faixa escura de piso + caixilhos
    for sv_ in (-1, 1):
        mb(0, sv_ * 14.85, 8.5, 69.6, 0.06, 12.1, glass, 'MASP_Vidro')
        mb(0, sv_ * 14.85, 8.5, 69.6, 0.2, 1.3, dark, 'MASP_FaixaPiso1')
        mb(0, sv_ * 14.85, 13.8, 69.6, 0.2, 1.1, dark, 'MASP_FaixaPiso2')
        mb(0, sv_ * 14.85, 20.0, 69.6, 0.2, 0.7, dark, 'MASP_FaixaTopo')
        mb(0, sv_ * 14.85, 17.3, 69.6, 0.1, 0.1, dark, 'MASP_Travessa')
    for su_ in (-1, 1):
        mb(su_ * 34.8, 0, 8.5, 0.06, 29.6, 12.1, glass, 'MASP_VidroTopo')
    k_ = -35.0
    while k_ <= 35.01:
        for sv_ in (-1, 1):
            mb(k_, sv_ * 14.82, 9.8, 0.1, 0.25, 10.2, dark, 'MASP_Caixilho')
        k_ += 1.75
    yield
    # escada / elevador sob o vao
    mb(-6.0, 0.0, 0.0, 9.0, 3.2, 8.0, conc, 'MASP_Escada')
    # bancos e postes no belvedere
    for u in range(-30, 31, 10):
        mb(u, S_ * 13.0, 0.0, 2.2, 0.5, 0.45, conc, 'Banco', 'Praca')
    for u in range(-34, 35, 17):
        mb(u, S_ * 15.6, 0.0, 0.14, 0.14, 8.0, M['M2_Poste'], 'Poste', 'Praca', CYL)
        mb(u, S_ * 15.6, 7.9, 0.7, 0.3, 0.15, M['M2_Luminaria'], 'Luminaria', 'Praca')
    log('MASP montado; lado Paulista s=%d' % S_)

def build_light():
    # sol de fim de tarde (azimute ~255, elevacao ~14 graus): luz viaja para ENE
    sun = asub.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 3000), unreal.Rotator(roll=0.0, pitch=-14.0, yaw=-15.0))
    sun.set_actor_label('Sol'); sun.set_folder_path('Luz')
    sc = sun.get_component_by_class(unreal.DirectionalLightComponent)
    setp(sc, 'mobility', unreal.ComponentMobility.MOVABLE)
    setp(sc, 'intensity', 14.0)
    setp(sc, 'atmosphere_sun_light', True)
    setp(sc, 'light_source_angle', 0.6)
    setp(sc, 'cast_shadows', True)
    sky = asub.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0)); sky.set_actor_label('Ceu'); sky.set_folder_path('Luz')
    sl = asub.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 2000)); sl.set_actor_label('LuzCeu'); sl.set_folder_path('Luz')
    slc = sl.get_component_by_class(unreal.SkyLightComponent)
    setp(slc, 'mobility', unreal.ComponentMobility.MOVABLE)
    setp(slc, 'real_time_capture', True)
    fog = asub.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0)); fog.set_actor_label('Neblina'); fog.set_folder_path('Luz')
    fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    setp(fc, 'fog_density', 0.004)
    setp(fc, 'fog_height_falloff', 0.25)
    setp(fc, 'enable_volumetric_fog', True)
    setp(fc, 'volumetric_fog_distance', 6000.0)
    try:
        cl = asub.spawn_actor_from_class(unreal.VolumetricCloud, unreal.Vector(0, 0, 0)); cl.set_actor_label('Nuvens'); cl.set_folder_path('Luz')
    except Exception as e:
        log('cloud', e)
    try:
        ppv = asub.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0)); ppv.set_actor_label('PosProcesso'); ppv.set_folder_path('Luz')
        setp(ppv, 'unbound', True)
        st = ppv.get_editor_property('settings')
        def pp(name, val):
            if val is None: return
            setp(st, 'override_' + name, True); setp(st, name, val)
        def en(cls, mem):
            try:
                return getattr(getattr(unreal, cls), mem)
            except Exception:
                log('enum ausente', cls, mem); return None
        if MODE == 'full':
            pp('dynamic_global_illumination_method', en('DynamicGlobalIlluminationMethod', 'LUMEN'))
            pp('reflection_method', en('ReflectionMethod', 'LUMEN'))
            pp('lumen_scene_lighting_quality', 1.0)
            pp('lumen_final_gather_quality', 1.0)
        else:
            pp('dynamic_global_illumination_method', en('DynamicGlobalIlluminationMethod', 'SCREEN_SPACE'))
            pp('reflection_method', en('ReflectionMethod', 'SCREEN_SPACE'))
        pp('auto_exposure_speed_up', 20.0)
        pp('auto_exposure_speed_down', 20.0)
        pp('auto_exposure_bias', 0.0)
        pp('bloom_intensity', 0.45)
        pp('vignette_intensity', 0.45)
        pp('ambient_occlusion_intensity', 0.5)
        pp('ambient_occlusion_radius', 90.0)
        pp('film_grain_intensity', 0.03)
        pp('motion_blur_amount', 0.0)
        ppv.set_editor_property('settings', st)
    except Exception as e:
        log('ppv', e)
    try:
        ps = asub.spawn_actor_from_class(unreal.PlayerStart, V(*Q(-45, 62, 1.0)), unreal.Rotator(0, 0, 0)); ps.set_folder_path('Jogo')
    except Exception as e:
        log('playerstart', e)
    cv('r.Shadow.Virtual.Enable 1')
    if MODE == 'full':
        for c_ in ('r.Lumen.Reflections.Allow 1', 'r.Lumen.DiffuseIndirect.Allow 1', 'r.DynamicGlobalIlluminationMethod 1', 'r.ReflectionMethod 1',
                   'sg.GlobalIlluminationQuality 3', 'sg.ReflectionQuality 3', 'sg.ShadowQuality 3', 'sg.PostProcessQuality 3', 'sg.EffectsQuality 3'):
            cv(c_)
    cv('r.VolumetricFog 1')
    for nm in ('r.DynamicGlobalIlluminationMethod', 'r.ReflectionMethod', 'r.Shadow.Virtual.Enable', 'r.GenerateMeshDistanceFields', 'r.RayTracing', 'r.Lumen.HardwareRayTracing', 'r.Nanite'):
        try:
            log('cvar', nm, '=', unreal.SystemLibrary.get_console_variable_int_value(nm))
        except Exception as e:
            log('cvar leitura', nm, str(e)[:60])

# ------------------------------------------------------------------ janela / captura
user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
user32.GetDC.restype = ctypes.c_void_p; user32.GetDC.argtypes = [ctypes.c_void_p]
user32.ReleaseDC.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
gdi32.CreateCompatibleDC.restype = ctypes.c_void_p; gdi32.CreateCompatibleDC.argtypes = [ctypes.c_void_p]
gdi32.CreateCompatibleBitmap.restype = ctypes.c_void_p; gdi32.CreateCompatibleBitmap.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
gdi32.SelectObject.restype = ctypes.c_void_p; gdi32.SelectObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
gdi32.BitBlt.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_uint32]
gdi32.GetDIBits.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint]
gdi32.DeleteObject.argtypes = [ctypes.c_void_p]
gdi32.DeleteDC.argtypes = [ctypes.c_void_p]
user32.SetWindowPos.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint]
user32.ShowWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]
user32.SetForegroundWindow.argtypes = [ctypes.c_void_p]
user32.GetWindowTextLengthW.argtypes = [ctypes.c_void_p]
user32.GetWindowTextW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]
user32.IsWindowVisible.argtypes = [ctypes.c_void_p]
user32.GetWindowThreadProcessId.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
_ENUM = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
try:
    user32.SetProcessDPIAware()
except Exception:
    pass

def find_hwnd():
    pid = os.getpid(); res = []
    def cb(h, l):
        p = wintypes.DWORD()
        user32.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and user32.IsWindowVisible(h):
            n = user32.GetWindowTextLengthW(h)
            if n > 0:
                buf = ctypes.create_unicode_buffer(n + 1)
                user32.GetWindowTextW(h, buf, n + 1)
                if 'Unreal Editor' in buf.value:
                    res.append(h)
        return True
    user32.EnumWindows(_ENUM(cb), 0)
    return res[0] if res else None

def window_front(on):
    try:
        h = find_hwnd()
        if not h:
            log('janela do editor nao achada'); return
        if on:
            user32.ShowWindow(h, 3)
            user32.SetWindowPos(h, ctypes.c_void_p(-1), 0, 0, 0, 0, 3)     # TOPMOST, NOMOVE|NOSIZE
            user32.SetForegroundWindow(h)
        else:
            user32.SetWindowPos(h, ctypes.c_void_p(-2), 0, 0, 0, 0, 3)     # NOTOPMOST
        log('janela', 'frente' if on else 'normal')
    except Exception as e:
        log('window_front', e)

def write_png(path, w, h, rgb):
    def chunk(t, d):
        c = struct.pack('>I', len(d)) + t + d
        return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    raw = bytearray(); rl = w * 3
    for y in range(h):
        raw.append(0); raw += rgb[y * rl:(y + 1) * rl]
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(bytes(raw), 3)) + chunk(b'IEND', b'')
    open(path, 'wb').write(png)

class BIH(ctypes.Structure):
    _fields_ = [('biSize', ctypes.c_uint32), ('biWidth', ctypes.c_int32), ('biHeight', ctypes.c_int32), ('biPlanes', ctypes.c_uint16),
                ('biBitCount', ctypes.c_uint16), ('biCompression', ctypes.c_uint32), ('biSizeImage', ctypes.c_uint32),
                ('biXPelsPerMeter', ctypes.c_int32), ('biYPelsPerMeter', ctypes.c_int32), ('biClrUsed', ctypes.c_uint32), ('biClrImportant', ctypes.c_uint32)]

def grab_screen(path):
    """print da tela inteira, reduzido a metade (amostragem), PNG."""
    w = user32.GetSystemMetrics(0); h = user32.GetSystemMetrics(1)
    hdc = user32.GetDC(None); mdc = gdi32.CreateCompatibleDC(hdc)
    bmp = gdi32.CreateCompatibleBitmap(hdc, w, h); gdi32.SelectObject(mdc, bmp)
    gdi32.BitBlt(mdc, 0, 0, w, h, hdc, 0, 0, 0x00CC0020 | 0x40000000)
    bi = BIH(); bi.biSize = ctypes.sizeof(BIH); bi.biWidth = w; bi.biHeight = -h; bi.biPlanes = 1; bi.biBitCount = 32
    buf = (ctypes.c_ubyte * (w * h * 4))()
    gdi32.GetDIBits(mdc, bmp, 0, h, buf, ctypes.byref(bi), 0)
    gdi32.DeleteObject(bmp); gdi32.DeleteDC(mdc); user32.ReleaseDC(None, hdc)
    raw = bytes(buf)
    w2, h2 = w // 2, h // 2
    out = bytearray()
    for y in range(h2):
        row = raw[(2 * y) * w * 4:(2 * y + 1) * w * 4]
        r = row[2::8][:w2]; g = row[1::8][:w2]; b = row[0::8][:w2]
        rr = bytearray(3 * w2); rr[0::3] = r; rr[1::3] = g; rr[2::3] = b
        out += rr
    write_png(path, w2, h2, out)

# ------------------------------------------------------------------ capturas (camera do viewport)
VIEWS = []
for _v in PS['views']:
    VIEWS.append((_v[0], tuple(_v[1]), tuple(_v[2])))
VIEWS.insert(2, ('3_masp_rua', Q(-45, 62, 1.7), Q(0, 0, 12.5)))
def setview(i):
    name, p, t = VIEWS[i]
    esub.set_level_viewport_camera_info(V(*p), unreal.MathLibrary.find_look_at_rotation(V(*p), V(*t)))
    log('camera', name)

def zip_all():
    zp = BASE + '/masp_paulista.zip'
    if os.path.exists(zp):
        os.rename(zp, BASE + '/masp_paulista_old_%d.zip' % int(time.time()))
    n = 0
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_STORED) as z:
        for f in sorted(glob.glob(OUT + '/*')):
            z.write(f, os.path.basename(f)); n += 1
        for f in glob.glob(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()).replace('\\', '/') + '/Screenshots/**/*.png', recursive=True):
            try:
                if os.path.getmtime(f) > T0:
                    z.write(f, 'saved_' + os.path.basename(f)); n += 1
            except Exception:
                pass
    log('zip', zp, n, 'arquivos', os.path.getsize(zp), 'bytes')

STATE = {'phase': 'wait', 'gen': None, 'q': [], 'h': None, 'throttle': None}

def make_queue(t0):
    q = []; t = t0
    for rnd, grabs in (('r1', False), ('r2', True)):
        for i, v in enumerate(VIEWS):
            q.append((t, 'move', i)); t += 16
            q.append((t, 'hr', i, rnd)); t += 7
            if grabs:
                q.append((t, 'grab', i, rnd)); t += 3
        t += 100
    q.append((t, 'finish'))
    STATE['q'] = q

def tick(dt):
    if STATE.get('busy'):
        return
    STATE['busy'] = True
    try:
        _tick(dt)
    finally:
        STATE['busy'] = False

def _tick(dt):
    try:
        el = time.time() - T0
        ph = STATE['phase']
        if ph == 'wait':
            if el < 25: return
            try:
                perf = unreal.get_default_object(unreal.EditorPerformanceSettings)
                STATE['throttle'] = perf.get_editor_property('throttle_cpu_when_not_foreground')
                perf.set_editor_property('throttle_cpu_when_not_foreground', False)
            except Exception as e:
                log('throttle', e)
            window_front(True)
            STATE['gen'] = build_gen(); STATE['phase'] = 'build'; STATE['tb'] = time.time()
            return
        if ph == 'build':
            t1 = time.time()
            while time.time() - t1 < 1.2:
                try:
                    next(STATE['gen'])
                except StopIteration:
                    STATE['phase'] = 'shots'
                    try: lsub.editor_set_game_view(True)
                    except Exception as e: log('game view', e)
                    window_front(True)
                    make_queue(el + 150.0)
                    log('build completo em %.0fs; capturas comecam em ~150s (shaders)' % (time.time() - STATE['tb']))
                    return
            return
        if ph != 'shots': return
        while STATE['q'] and STATE['q'][0][0] <= el:
            it = STATE['q'].pop(0)
            if it[1] == 'move':
                setview(it[2])
            elif it[1] == 'hr':
                nm = VIEWS[it[2]][0]
                path = OUT + '/' + it[3] + '_' + nm + '_hr.png'
                cv('HighResShot 1600x900 filename="%s"' % path)
                log('HighResShot', path)
            elif it[1] == 'grab':
                nm = VIEWS[it[2]][0]
                path = OUT + '/' + it[3] + '_' + nm + '_tela.png'
                grab_screen(path)
                log('grab', path)
            elif it[1] == 'finish':
                try: lsub.editor_set_game_view(False)
                except Exception: pass
                setview(0)
                try:
                    lsub.save_current_level()
                except Exception as e:
                    log('save final', e)
                window_front(False)
                try:
                    if STATE['throttle'] is not None:
                        unreal.get_default_object(unreal.EditorPerformanceSettings).set_editor_property('throttle_cpu_when_not_foreground', STATE['throttle'])
                except Exception as e:
                    log('throttle restore', e)
                zip_all()
                open(OUT + '/done.txt', 'w').write('ok')
                log('fim')
                unreal.unregister_slate_post_tick_callback(STATE['h'])
                STATE['phase'] = 'done'
    except Exception:
        log('ERRO', traceback.format_exc())
        STATE['phase'] = 'done'
        try: unreal.unregister_slate_post_tick_callback(STATE['h'])
        except Exception: pass
        try:
            zip_all()
        except Exception as e:
            log('zip erro', e)
        open(OUT + '/done.txt', 'w').write('erro')

STATE['h'] = unreal.register_slate_post_tick_callback(tick)
log('tick registrado')
