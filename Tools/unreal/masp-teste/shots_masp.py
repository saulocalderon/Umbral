# 1brau - capturas do nivel L_MASP pelo viewport do editor (HighResShot 1920x1080), em 4 angulos:
# calcada da Av. Paulista, de frente, sob o vao livre e aereo.
# Roda dentro do UnrealEditor pelo dispatcher init_unreal.py quando existe SHOTS_MASP.flag.
import unreal, json, math, os, time, traceback
# Pasta de trabalho (flags, scene.json, logs e capturas). Fica FORA do repositorio.
# Ordem: variavel de ambiente UMBRAL_MASP_DIR > arquivo umbral_masp_dir.txt ao lado deste script
# > <pasta do projeto>/../masp-teste. Veja o README desta pasta.
def _resolve_base():
    env = os.environ.get('UMBRAL_MASP_DIR', '').strip().strip('"')
    if env:
        return os.path.abspath(env).replace('\\', '/')
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        here = None
    if here:
        # Os scripts sao copiados para a pasta de trabalho: se scene.json esta ao lado, e ela.
        if os.path.isfile(os.path.join(here, 'scene.json')):
            return here.replace('\\', '/')
        side = os.path.join(here, 'umbral_masp_dir.txt')
        if os.path.isfile(side):
            with open(side, encoding='utf-8') as f:
                p = f.read().strip().strip('"')
            if p:
                return os.path.abspath(p).replace('\\', '/')
    try:
        proj = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
        return os.path.abspath(os.path.join(proj, '..', 'masp-teste')).replace('\\', '/')
    except Exception:
        return os.path.abspath('masp-teste').replace('\\', '/')

def load_scene():
    """Le scene.json (gerado por prep_scene.py a partir do OpenStreetMap, ODbL)."""
    path = os.path.join(BASE, 'scene.json')
    if not os.path.isfile(path):
        raise RuntimeError('scene.json nao encontrado em %s - rode prep_scene.py antes (veja o README)' % BASE)
    with open(path, encoding='utf-8') as f:
        return json.load(f)

BASE = _resolve_base()
SCENE = load_scene()
OUT = BASE + '/shots_vp'
os.makedirs(OUT, exist_ok=True)
LOG = BASE + '/log_vp.txt'
def log(*a):
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
lsub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
esub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

def V(x, y, z):
    return unreal.Vector(x * 100.0, -y * 100.0, z * 100.0)

m = SCENE['masp']
a = math.radians(m['yaw_enu'])
U = (math.cos(a), math.sin(a)); W = (-math.sin(a), math.cos(a)); C = (m['cx'], m['cy'])
d = (m['paulista_pt'][0] - C[0], m['paulista_pt'][1] - C[1])
s = 1.0 if d[0] * W[0] + d[1] * W[1] > 0 else -1.0
def Q(u, v, z):
    x = C[0] + u * U[0] + v * s * W[0]; y = C[1] + u * U[1] + v * s * W[1]
    return (x, y, z)
# (posicao, alvo, fov) em metros, v>0 = lado da Av. Paulista
VIEWS = [
    ('1_rua_paulista', Q(-58, 64, 1.7), Q(0, 0, 12.0), 75.0),
    ('2_frente_paulista', Q(6, 64, 1.7), Q(0, 0, 12.0), 75.0),
    ('3_vao_livre', Q(-31, 9, 1.7), Q(30, -6, 9.0), 85.0),
    ('4_aereo', Q(-115, 135, 80.0), Q(5, -5, 5.0), 60.0),
]
ST = {'t0': time.time(), 'i': 0, 'next': 75.0, 'stage': 'move', 'h': None, 'loaded': False}

def setview(i):
    name, p, t, fov = VIEWS[i]
    rot = unreal.MathLibrary.find_look_at_rotation(V(*p), V(*t))
    esub.set_level_viewport_camera_info(V(*p), rot)
    try:
        unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
        lsub.editor_set_viewport_realtime(True)
    except Exception:
        pass
    try:
        k = lsub.get_active_viewport_config_key()
        unreal.UnrealEditorSubsystem  # noop
    except Exception:
        pass
    world = esub.get_editor_world()
    unreal.SystemLibrary.execute_console_command(world, 'FOV %g' % fov)
    log('camera', name, [round(x, 1) for x in p], 'alvo', [round(x, 1) for x in t])

def tick(dt):
    try:
        el = time.time() - ST['t0']
        if not ST['loaded']:
            if el > 15:
                lsub.load_level('/Game/Umbral/Testes/L_MASP')
                ST['loaded'] = True
                log('L_MASP carregado')
            return
        if el < ST['next']:
            return
        i = ST['i']
        if i >= len(VIEWS):
            p, t = VIEWS[0][1], VIEWS[0][2]
            esub.set_level_viewport_camera_info(V(*p), unreal.MathLibrary.find_look_at_rotation(V(*p), V(*t)))
            with open(OUT + '/done.txt', 'w') as f:
                f.write('ok')
            log('fim')
            unreal.unregister_slate_post_tick_callback(ST['h'])
            return
        name = VIEWS[i][0]
        if ST['stage'] == 'move':
            setview(i)
            ST['stage'] = 'shot'; ST['next'] = el + 12
        else:
            path = OUT + '/' + name + '.png'
            unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
            log('highres', path)
            ST['stage'] = 'move'; ST['i'] = i + 1; ST['next'] = el + 8
    except Exception:
        log('ERRO', traceback.format_exc())
        try:
            unreal.unregister_slate_post_tick_callback(ST['h'])
        except Exception:
            pass
log('shots script iniciado')
ST['h'] = unreal.register_slate_post_tick_callback(tick)
