# 1brau - Av. Paulista v4: plantas reais GeoSampa extrudadas (glb), fachadas procedurais, arvores GeoSampa (ISM), MASP detalhado. Antes: MASP v2 passe de acabamento (Lumen, materiais procedurais, geometria detalhada) + capturas.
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
    OUT = open(BASE + '/v4_out.txt').read().strip().replace('\\', '/')
except Exception:
    OUT = BASE + '/v4out_' + time.strftime('%H%M%S')
os.makedirs(OUT, exist_ok=True)

def log(*a):
    msg = ' '.join(str(x) for x in a)
    try:
        unreal.log('[PAULISTA4] ' + msg)
    except Exception:
        pass
    with open(OUT + '/log.txt', 'a', encoding='utf-8') as f:
        f.write(time.strftime('%H:%M:%S ') + msg + '\n')

log('v4 iniciado, modo', MODE, 'saida', OUT)

# ------------------------------------------------------------------ cena do MASP detalhado (scene.json do teste do MASP, ODbL)
# Ordem: <pasta de trabalho>/scene.json > referencial 'masp' dentro de v4_scene.json (calculado por prep_v4.py).
def load_masp_scene():
    p = os.path.join(BASE, 'scene.json')
    if os.path.isfile(p):
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    return None
SCENE = load_masp_scene()
PS = json.load(open(BASE + '/v4_scene.json'))
if SCENE is None:
    if 'masp' not in PS:
        raise RuntimeError('sem scene.json nem referencial masp em v4_scene.json')
    SCENE = {'masp': PS['masp'], 'buildings': [], 'roads': [], 'parks': [], 'trees': []}
log('v4: %d glbs, %d arvores, %d vistas' % (len(PS['glbs']), len(PS['trees']), len(PS['views'])))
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
LEVEL = uniq_asset('/Game/Umbral/Testes/L_Paulista_v4')
MATDIR = '/Game/Umbral/Testes/Paulista_v4_mats'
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


# ------------------------------------------------------------------ v4: material universal da cidade (cor por vertice + codigo no alfa)
CITY_PRE = """
float code = floor(VA * 10.0 + 0.001);
float3 base = VC;
float u = UV0.x; float v = UV0.y;
float seed = UV1.x; float fh = max(UV1.y, 2.6);
float3 col = base; float rough = 0.85; float metal = 0.0;
float hz = frac(sin(dot(floor(WP.xy / 3700.0), float2(12.9898, 78.233))) * 43758.5453);
float n2 = frac(sin(dot(floor(WP.xy / 300.0), float2(39.346, 11.135))) * 24634.6345);
if (code < 0.5) {
  col = base * (0.85 + 0.25 * hz) * (0.92 + 0.12 * n2); rough = 0.92;
} else if (code < 1.5) {
  float2 g = frac(UV0 / 0.6); float gl = step(0.05, g.x) * step(0.05, g.y);
  col = base * lerp(0.8, 1.0, gl) * (0.93 + 0.1 * n2); rough = 0.88;
} else if (code < 2.5) {
  col = base * (0.85 + 0.3 * n2); rough = 0.95;
} else if (code < 3.5) {
  col = base * (0.9 + 0.15 * hz); rough = 0.8;
} else if (code < 6.5) {
  float fl = floor(v / fh); float fy = frac(v / fh);
  float bayw = (code < 4.5) ? 2.7 : 1.5;
  float bx = frac(u / bayw); float bi = floor(u / bayw);
  float r = frac(sin(bi * 12.9898 + fl * 78.233 + seed * 437.585) * 43758.5453);
  float3 glass = lerp(float3(0.02, 0.026, 0.034), float3(0.09, 0.10, 0.11), r);
  float win = 0.0;
  if (code < 4.5) win = step(0.2, bx) * step(bx, 0.8) * step(0.28, fy) * step(fy, 0.82);
  else if (code < 5.5) win = step(0.33, fy) * step(fy, 0.86) * step(0.06, bx);
  else win = step(0.14, fy) * step(0.035, bx) * step(bx, 0.965);
  float3 wallc = base * (0.93 + 0.1 * frac(sin(fl * 3.1 + seed * 91.0) * 437.5));
  if (code > 5.5) { glass = lerp(base * 0.32, base * 0.55, r * 0.6); wallc = base * 0.72; }
  if (v < fh * 1.2 && code < 5.5) { win = step(0.1, fy) * step(fy, 0.92) * step(0.05, frac(u / 4.2)); glass = float3(0.025, 0.03, 0.035); }
  if (v < 0.12) win = 0.0;
  col = lerp(wallc, glass, win);
  rough = lerp(0.82, (code > 5.5) ? 0.06 : 0.12, win);
  metal = win * ((code > 5.5) ? 0.75 : 0.3);
} else if (code < 7.5) {
  col = base * (0.92 + 0.1 * n2); rough = 0.85;
} else if (code < 8.5) {
  col = base; rough = 0.1; metal = 0.6;
} else {
  col = base; rough = 0.6;
}
"""
def city_mat(name):
    m = newmat(name)
    vc = MEL.create_material_expression(m, unreal.MaterialExpressionVertexColor, -1000, 0)
    t0 = MEL.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -1000, 150)
    t1 = MEL.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -1000, 250)
    try: t1.set_editor_property('coordinate_index', 1)
    except Exception as e: log('uv1', e)
    wp = MEL.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1000, 350)
    names = ['VC', 'VA', 'UV0', 'UV1', 'WP']
    def wire(node):
        oks = [MEL.connect_material_expressions(vc, '', node, 'VC'), MEL.connect_material_expressions(vc, 'A', node, 'VA'),
               MEL.connect_material_expressions(t0, '', node, 'UV0'), MEL.connect_material_expressions(t1, '', node, 'UV1'),
               MEL.connect_material_expressions(wp, '', node, 'WP')]
        if not all(oks): log('  conexao city falhou', oks)
    cc = custom(m, CITY_PRE + 'return col;', F3, names, -500, 0); wire(cc)
    MEL.connect_material_property(cc, '', MP.MP_BASE_COLOR)
    rc = custom(m, CITY_PRE + 'return rough;', F1, names, -500, 200); wire(rc)
    MEL.connect_material_property(rc, '', MP.MP_ROUGHNESS)
    mc = custom(m, CITY_PRE + 'return metal;', F1, names, -500, 400); wire(mc)
    MEL.connect_material_property(mc, '', MP.MP_METALLIC)
    MEL.connect_material_property(const1(m, 0.5, -500, 550), '', MP.MP_SPECULAR)
    finish(m)
    return m

# ------------------------------------------------------------------ v4: importacao de glb (Interchange) + calibracao de eixos
MESHDIR = MATDIR.replace('_mats', '_meshes')
GLB = BASE + '/v4glb'
CAL = {'yaw': 0.0, 'scale': unreal.Vector(1, 1, 1), 'ok': False}
def import_glb(name):
    path = GLB + '/' + name + '.glb'
    dest = MESHDIR + '/' + name
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', path)
    t.set_editor_property('destination_path', dest)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False)
    try:
        tools.import_asset_tasks([t])
    except Exception as e:
        log('import erro', name, str(e)[:160]); return None
    cands = []
    try: cands += list(t.get_editor_property('imported_object_paths') or [])
    except Exception: pass
    try: cands += list(unreal.EditorAssetLibrary.list_assets(dest, True, False))
    except Exception: pass
    for p in cands:
        try:
            a = unreal.load_asset(str(p).split('.')[0] if False else str(p))
        except Exception:
            a = None
        if isinstance(a, unreal.StaticMesh):
            return a
    log('import sem StaticMesh', name, [str(c) for c in cands][:6])
    return None

def post_mesh(mesh, nanite=True):
    if nanite:
        try:
            sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
            ns = mesh.get_editor_property('nanite_settings')
            ns.set_editor_property('enabled', True)
            sms.set_nanite_settings(mesh, ns, True)
        except Exception as e:
            if not STATE.get('nanite_err'): log('nanite', str(e)[:140]); STATE['nanite_err'] = True
    try:
        bs = mesh.get_editor_property('body_setup')
        bs.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    except Exception as e:
        if not STATE.get('col_err'): log('colisao', str(e)[:140]); STATE['col_err'] = True

def calibrate():
    m = import_glb('P4_calib')
    if m is None:
        log('CALIBRACAO: import falhou'); return False
    bb = m.get_bounding_box()
    mn = [bb.min.x, bb.min.y, bb.min.z]; mx = [bb.max.x, bb.max.y, bb.max.z]
    ext = [mx[i] - mn[i] for i in range(3)]
    order = sorted(range(3), key=lambda i: ext[i])   # E (1 m), N (2 m), U (3 m)
    ax_e, ax_n, ax_u = order
    s = ext[ax_e]
    def sgn(i): return 1.0 if abs(mx[i]) >= abs(mn[i]) else -1.0
    e = [0.0, 0.0, 0.0]; e[ax_e] = sgn(ax_e)
    n = [0.0, 0.0, 0.0]; n[ax_n] = sgn(ax_n)
    up = [0.0, 0.0, 0.0]; up[ax_u] = sgn(ax_u)
    log('calibracao bbox', [round(x, 1) for x in mn], [round(x, 1) for x in mx], 'E', e, 'N', n, 'U', up, 'unid/m', round(s, 2))
    if up != [0.0, 0.0, 1.0]:
        log('AVISO: vertical importada nao e +Z', up)
    a = math.atan2(e[1], e[0]); yaw = -math.degrees(a)
    ca, sa = math.cos(-a), math.sin(-a)
    n2 = (n[0] * ca - n[1] * sa, n[0] * sa + n[1] * ca)
    f = 100.0 / max(s, 1e-6)
    sc = [f, f, f]
    if n2[1] > 0:   # norte foi para +Y: espelhar o eixo local que carrega o norte
        sc[ax_n] = -f
    CAL['yaw'] = yaw; CAL['scale'] = unreal.Vector(*sc); CAL['ok'] = True
    a_ = asub.spawn_actor_from_object(m, unreal.Vector(0, 0, 0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a_.set_actor_scale3d(CAL['scale'])
    try:
        o, bx = a_.get_actor_bounds(False)
        log('calibracao teste: centro', [round(o.x), round(o.y), round(o.z)], 'meia', [round(bx.x), round(bx.y), round(bx.z)], '(esperado centro 50,-100,150 meia 50,100,150)')
    except Exception as e2:
        log('bounds', e2)
    asub.destroy_actor(a_)
    log('calibracao: yaw %.1f escala %s' % (yaw, sc))
    return True

def place_mesh(mesh, ox, oy, label, folder, mat):
    a = asub.spawn_actor_from_object(mesh, V(ox, oy, 0.0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=CAL['yaw']))
    a.set_actor_scale3d(CAL['scale'])
    try:
        smc = a.static_mesh_component
        smc.set_material(0, mat)
        try:
            for i in range(1, int(smc.get_num_materials())): smc.set_material(i, mat)
        except Exception: pass
        smc.set_mobility(unreal.ComponentMobility.STATIC)
    except Exception as e:
        log('place', label, str(e)[:120])
    a.set_actor_label(label); a.set_folder_path(folder)
    N[0] += 1
    return a

# ------------------------------------------------------------------ v4: ISM (Subobject Data Subsystem)
ISMINFO = {'ok': None}
def make_ism(mesh, mat, label, folder):
    a = asub.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0))
    a.set_actor_label(label); a.set_folder_path(folder)
    comp = None
    try:
        sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        hs = sds.k2_gather_subobject_data_for_instance(a)
        p = unreal.AddNewSubobjectParams(parent_handle=hs[0], new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None)
        r = sds.add_new_subobject(p)
        h = r[0] if isinstance(r, (tuple, list)) else r
        d = unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h)
        comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(d)
        if not isinstance(comp, unreal.InstancedStaticMeshComponent):
            log('subobject devolveu', type(comp)); comp = None
    except Exception as e:
        log('subobject falhou', str(e)[:200]); comp = None
    if comp is None:
        try:
            comp = a.get_component_by_class(unreal.InstancedStaticMeshComponent)
        except Exception: comp = None
    if comp is None:
        asub.destroy_actor(a); return None, None
    comp.set_static_mesh(mesh); comp.set_material(0, mat)
    try: comp.set_mobility(unreal.ComponentMobility.STATIC)
    except Exception: pass
    return a, comp

def add_instances(comp, tfs):
    try:
        comp.add_instances(tfs, False)
    except Exception as e:
        log('add_instances', str(e)[:120], '-> um a um')
        for tf in tfs: comp.add_instance(tf)
    return comp.get_instance_count()

def tree_tf(x, y, sc, yaw):
    f = CAL['scale']
    return unreal.Transform(location=V(x, y, 0.1), rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            scale=unreal.Vector(abs(f.x) * sc, abs(f.y) * sc, abs(f.z) * sc))

def cl_dist(x, y):
    best = 1e9
    for p in PS['cl'][::2]:
        d = (p[0] - x) ** 2 + (p[1] - y) ** 2
        if d < best: best = d
    return math.sqrt(best)

def build_gen():
    t = time.time()
    try:
        lsub.new_level(LEVEL, False)
    except TypeError:
        lsub.new_level(LEVEL)
    log('nivel criado')
    yield
    build_materials()
    simple_mat('Chao', '#8a867e', 0.95)
    CITY = city_mat('M4_Cidade')
    yield
    M = MATS
    pav = make_mic('MI_Pavimento_MASP', M['M2_Pavimento'], {'Yaw': math.radians(-YAW_MASP)})
    PAV.append(pav)
    cl = PS['cl']
    cxm = sum(p[0] for p in cl) / len(cl); cym = sum(p[1] for p in cl) / len(cl)
    box(cxm, cym, -1.0, 9000, 9000, 1.0, 0, M['Chao'], 'Chao', 'Cidade')
    yield
    if not calibrate():
        log('ERRO: sem calibracao/import de glb; seguindo so com MASP')
    yield
    nb = 0; tri = 0
    if CAL['ok']:
        for g in sorted(PS['glbs'], key=lambda q: (q['kind'] != 'G', (q['ox'] ** 2 + q['oy'] ** 2))):
            m = import_glb(g['name'])
            if m is None: continue
            post_mesh(m, True)
            place_mesh(m, g['ox'], g['oy'], g['name'], 'Cidade/' + ('Predios' if g['kind'] == 'B' else 'Chao_Ruas'), CITY)
            nb += 1; tri += g['tris']
            yield
    log('malhas da cidade: %d de %d, %d triangulos' % (nb, len(PS['glbs']), tri))
    yield
    # arvores: 9 especies x 2 variantes, ISM por malha
    rng = random.Random(23)
    groups = {}
    for tr in PS['trees']:
        x, y, sp, h, cr, src = tr
        var = rng.randint(0, 1)
        groups.setdefault('P4_arv_%s_%d' % (sp, var), []).append(tr)
    NOM = {'tipuana': 14.0, 'sibipiruna': 11.0, 'ipe_amarelo': 9.0, 'ipe_roxo': 9.0, 'ipe_verde': 9.0, 'pequena': 6.0, 'palmeira': 12.0, 'mata': 17.0, 'quaresmeira': 7.0}
    ni = 0; fallback = []
    for name, L in sorted(groups.items()):
        m = import_glb(name) if CAL['ok'] else None
        if m is None: continue
        post_mesh(m, True)
        tfs = []
        for x, y, sp, h, cr, src in L:
            if h: sc = max(0.55, min(1.6, h / NOM[sp]))
            elif src == 'copa_trianon': sc = rng.uniform(0.9, 1.3)
            else: sc = rng.uniform(0.75, 1.25)
            tfs.append((x, y, sc, rng.uniform(0, 360)))
        a, comp = (None, None)
        if ISMINFO['ok'] is not False:
            a, comp = make_ism(m, CITY, 'ISM_' + name, 'Cidade/Arvores')
        if comp is not None:
            c = add_instances(comp, [tree_tf(*q) for q in tfs])
            ISMINFO['ok'] = c > 0
            ni += c
            if c == 0:
                asub.destroy_actor(a); fallback.append((m, tfs))
        else:
            ISMINFO['ok'] = False; fallback.append((m, tfs))
        yield
    log('arvores ISM: %d instancias, ISM ok=%s' % (ni, ISMINFO['ok']))
    if fallback:
        k = 0
        for m, tfs in fallback:
            for x, y, sc, yaw in tfs:
                if cl_dist(x, y) > 140: continue
                a = asub.spawn_actor_from_object(m, V(x, y, 0.1), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
                f = CAL['scale']; a.set_actor_scale3d(unreal.Vector(abs(f.x) * sc, abs(f.y) * sc, abs(f.z) * sc))
                a.static_mesh_component.set_material(0, CITY); a.set_folder_path('Cidade/Arvores'); k += 1
                if k % 300 == 0: yield
        log('arvores como atores (fallback, so <140 m do eixo):', k)
    yield
    # lanchonete generica no terreo da Av. Paulista 1000 (sem marca/logo)
    try:
        for bx_ in PS['store']:
            cx, cy, z0, sx, sy, sz, yaw, hexc, kind = bx_
            mn = 'Loja_' + hexc.strip('#')
            if mn not in MATS:
                simple_mat(mn, hexc, 0.15 if kind == 'vidro' else 0.6, 0.6 if kind == 'vidro' else 0.0)
            box(cx, cy, z0, sx, sy, sz, yaw, MATS[mn], 'Lanchonete_' + kind, 'Cidade/Lanchonete')
        sg = PS['sign']
        tr_ = asub.spawn_actor_from_class(unreal.TextRenderActor, V(sg['x'], sg['y'], sg['z']))
        tr_.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=math.degrees(math.atan2(-sg['ny'], sg['nx']))), False)
        tc = tr_.get_component_by_class(unreal.TextRenderComponent)
        tc.set_text(sg['text'])
        setp(tc, 'world_size', 70.0)
        try: tc.set_text_render_color(unreal.Color(r=255, g=199, b=44, a=255))
        except Exception as e: log('cor texto', e)
        try: tc.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
        except Exception as e: log('alinh texto', e)
        try: tc.set_vertical_alignment(unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception: pass
        tr_.set_actor_label('Lanchonete_Placa'); tr_.set_folder_path('Cidade/Lanchonete')
        log('lanchonete ok')
    except Exception as e:
        log('lanchonete erro', traceback.format_exc()[-300:])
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
        unreal.EditorAssetLibrary.save_directory(MESHDIR, True, True)
    except Exception as e:
        log('save', e)
    log('cena pronta: %d atores/malhas em %.0fs' % (N[0], time.time() - t))

def build_masp_gen():
    M = MATS
    F = 'MASP'
    conc, red, glass, dark = M['M2_Concreto_Forma'], M['M2_Vermelho'], M['M2_Vidro'], M['M2_Caixilho']
    # belvedere (piso da praca) com pavimento em lajes
    front, back = S_ * 16.5, -S_ * 52.0
    mb(0, (front + back) / 2, 0.0, 92, abs(front - back), 0.17, PAV[0], 'MASP_Belvedere')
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
    zp = BASE + '/masp_paulista_v4.zip'
    if os.path.exists(zp):
        os.rename(zp, BASE + '/masp_paulista_v4_old_%d.zip' % int(time.time()))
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
                    make_queue(el + 200.0)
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
