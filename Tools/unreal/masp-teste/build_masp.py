# 1brau - teste visual do MASP no Unreal Engine 5.8 (nivel /Game/Umbral/Testes/L_MASP).
# Monta o MASP com as medidas publicadas e os vizinhos (predios, ruas, parques, arvores) do
# OpenStreetMap (© colaboradores do OpenStreetMap, ODbL), lidos de scene.json.
# Roda dentro do UnrealEditor pelo dispatcher init_unreal.py quando existe RUN_MASP.flag
# (nao use -ExecutePythonScript: ele fecha o editor ao terminar o script).
import unreal, json, math, os, time, random, traceback
# Pasta de trabalho (flags, scene.json, logs e capturas). Fica FORA do repositorio.
# Ordem: variavel de ambiente UMBRAL_MASP_DIR (o dispatcher e o run_masp.ps1 definem) >
# scene.json ao lado deste script > arquivo umbral_masp_dir.txt ao lado deste script >
# <pasta do projeto>/../masp-teste. Veja o README desta pasta.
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
SHOTS = BASE + '/shots'
LEVEL = '/Game/Umbral/Testes/L_MASP'
MATDIR = '/Game/Umbral/Testes/Materiais'
os.makedirs(SHOTS, exist_ok=True)
def log(*a):
    msg = ' '.join(str(x) for x in a)
    unreal.log('[MASP] ' + msg)
    with open(BASE + '/log.txt', 'a', encoding='utf-8') as f:
        f.write(time.strftime('%H:%M:%S ') + msg + '\n')

asub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lsub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
esub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assub = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
MEL = unreal.MaterialEditingLibrary
CUBE = unreal.load_asset('/Engine/BasicShapes/Cube.Cube')
CYL = unreal.load_asset('/Engine/BasicShapes/Cylinder.Cylinder')
SPH = unreal.load_asset('/Engine/BasicShapes/Sphere.Sphere')

def lin(h):
    h = h.lstrip('#'); out = []
    for i in (0, 2, 4):
        c = int(h[i:i+2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return out

MATS = {}
def make_mat(name, hexcol, rough=0.8, metal=0.0, spec=0.5):
    path = MATDIR + '/' + name
    if assub.does_asset_exist(path):
        assub.delete_asset(path)
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, MATDIR, unreal.Material, unreal.MaterialFactoryNew())
    r, g, b = lin(hexcol)
    c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property('constant', unreal.LinearColor(r, g, b, 1.0))
    MEL.connect_material_property(c, '', unreal.MaterialProperty.MP_BASE_COLOR)
    for val, prop, y in ((rough, unreal.MaterialProperty.MP_ROUGHNESS, 150), (metal, unreal.MaterialProperty.MP_METALLIC, 250), (spec, unreal.MaterialProperty.MP_SPECULAR, 350)):
        k = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -400, y)
        k.set_editor_property('r', val)
        MEL.connect_material_property(k, '', prop)
    MEL.recompile_material(m)
    assub.save_loaded_asset(m)
    MATS[name] = m
    return m

def V(x, y, z):  # metros ENU -> cm Unreal (X=leste, Y=sul)
    return unreal.Vector(x * 100.0, -y * 100.0, z * 100.0)

N = [0]
def box(cx, cy, z0, sx, sy, sz, yaw_enu, mat, label=None, folder='Cidade', mesh=None):
    mesh = mesh or CUBE
    a = asub.spawn_actor_from_object(mesh, V(cx, cy, z0 + sz / 2.0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=-yaw_enu))
    a.set_actor_scale3d(unreal.Vector(max(sx, 0.01), max(sy, 0.01), max(sz, 0.01)))
    a.static_mesh_component.set_material(0, MATS[mat])
    if label: a.set_actor_label(label)
    a.set_folder_path(folder)
    N[0] += 1
    return a

def build():
    t0 = time.time()
    if assub.does_asset_exist(LEVEL):
        assub.delete_asset(LEVEL)
    try:
        lsub.new_level(LEVEL, False)
    except TypeError:
        lsub.new_level(LEVEL)
    log('nivel criado', LEVEL)
    make_mat('M_MASP_Vermelho', '#B81D24', 0.75)
    make_mat('M_MASP_Vidro', '#2B3740', 0.06, 0.85, 0.5)
    make_mat('M_MASP_Caixilho', '#1A1A1C', 0.5, 0.6)
    make_mat('M_Concreto', '#8F8C85', 0.9)
    make_mat('M_Belvedere', '#B3AEA4', 0.85)
    make_mat('M_Calcada', '#A6A29A', 0.9)
    make_mat('M_Asfalto', '#2E2F31', 0.92)
    make_mat('M_Faixa', '#E8E6DF', 0.7)
    make_mat('M_Grama', '#4B6A32', 0.95)
    make_mat('M_Tronco', '#4A3B2C', 0.95)
    make_mat('M_Copa1', '#2D5126', 0.9)
    make_mat('M_Copa2', '#3B6230', 0.9)
    make_mat('M_Predio1', '#D5CFC3', 0.85)
    make_mat('M_Predio2', '#BCB7AD', 0.85)
    make_mat('M_Predio3', '#E3E0D8', 0.85)
    make_mat('M_Predio4', '#9DA3A7', 0.8)
    make_mat('M_PredioVidro', '#4C5B64', 0.15, 0.5)
    log('materiais ok')
    with unreal.ScopedSlowTask(5, 'Montando MASP', False) as task:
        task.make_dialog(False)
        # chao
        box(0, 0, -1.0, 1400, 1400, 1.0, 0, 'M_Calcada', 'Chao', 'Cidade')
        task.enter_progress_frame(1)
        for r in SCENE['parks']:
            cx, cy, sx, sy, a = r
            box(cx, cy, 0.0, sx + 0.3, sy + 0.3, 0.02, a, 'M_Grama', None, 'Cidade/Parques')
        for r in SCENE['roads']:
            cx, cy, L, w, a, pa = r
            box(cx, cy, 0.0, L, w, 0.035, a, 'M_Asfalto', None, 'Cidade/Ruas')
        task.enter_progress_frame(1)
        for i, t in enumerate(SCENE['trees']):
            x, y, h, cr = t
            box(x, y, 0.0, 0.5, 0.5, h * 0.55, 0, 'M_Tronco', None, 'Cidade/Arvores', CYL)
            box(x, y, h * 0.45, cr, cr, h * 0.6, 0, 'M_Copa1' if i % 2 else 'M_Copa2', None, 'Cidade/Arvores', SPH)
        task.enter_progress_frame(1)
        for b in SCENE['buildings']:
            cx, cy, sx, sy, a = b['r']
            h, mh = b['h'], b['mh']
            rnd = (b['id'] * 2654435761) % 100
            if h > 40 and rnd < 40: mat = 'M_PredioVidro'
            else: mat = ['M_Predio1', 'M_Predio2', 'M_Predio3', 'M_Predio4'][rnd % 4]
            box(cx, cy, mh, sx, sy, max(h - mh, 0.5), a, mat, None, 'Cidade/Predios')
        task.enter_progress_frame(1)
        build_masp()
        task.enter_progress_frame(1)
    # luz de tarde (sol a oeste-noroeste, ~35 graus)
    sun = asub.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 3000), unreal.Rotator(roll=0.0, pitch=-32.0, yaw=30.0))
    sun.set_actor_label('Sol'); sun.set_folder_path('Luz')
    sc = sun.get_component_by_class(unreal.DirectionalLightComponent)
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    for k, v in (('intensity', 10.0), ('atmosphere_sun_light', True), ('light_color', unreal.Color(255, 244, 228, 255))):
        try: sc.set_editor_property(k, v)
        except Exception as e: log('sun prop', k, e)
    sky = asub.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0)); sky.set_actor_label('Ceu'); sky.set_folder_path('Luz')
    sl = asub.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 2000)); sl.set_actor_label('LuzCeu'); sl.set_folder_path('Luz')
    slc = sl.get_component_by_class(unreal.SkyLightComponent)
    slc.set_mobility(unreal.ComponentMobility.MOVABLE)
    try: slc.set_editor_property('real_time_capture', True)
    except Exception as e: log('skylight', e)
    fog = asub.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0)); fog.set_actor_label('Neblina'); fog.set_folder_path('Luz')
    try:
        fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
        fc.set_editor_property('fog_density', 0.006)
    except Exception as e: log('fog', e)
    try:
        cl = asub.spawn_actor_from_class(unreal.VolumetricCloud, unreal.Vector(0, 0, 0)); cl.set_actor_label('Nuvens'); cl.set_folder_path('Luz')
    except Exception as e: log('cloud', e)
    try:
        ppv = asub.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0)); ppv.set_actor_label('PosProcesso'); ppv.set_folder_path('Luz')
        ppv.set_editor_property('unbound', True)
    except Exception as e: log('ppv', e)
    # PlayerStart na calcada do lado do Trianon
    try:
        p = view_points()['rua'][0]
        ps = asub.spawn_actor_from_class(unreal.PlayerStart, V(p[0], p[1], 1.0), unreal.Rotator(0, 0, 0))
        ps.set_folder_path('Jogo')
    except Exception as e: log('playerstart', e)
    lsub.save_current_level()
    log('cena pronta: %d atores em %.0fs' % (N[0], time.time() - t0))

def masp_frame():
    m = SCENE['masp']
    a = math.radians(m['yaw_enu'])
    U = (math.cos(a), math.sin(a)); W = (-math.sin(a), math.cos(a))
    C = (m['cx'], m['cy'])
    d = (m['paulista_pt'][0] - C[0], m['paulista_pt'][1] - C[1])
    s = 1.0 if d[0] * W[0] + d[1] * W[1] > 0 else -1.0  # +s*W aponta para a Paulista
    return C, U, W, s, m['yaw_enu']

def P(u, v):
    C, U, W, s, a = masp_frame()
    return (C[0] + u * U[0] + v * W[0], C[1] + u * U[1] + v * W[1])

def build_masp():
    C, U, W, s, a = masp_frame()
    F = 'MASP'
    def mb(u, v, z0, su, sv, sz, mat, label=None):
        x, y = P(u, v)
        return box(x, y, z0, su, sv, sz, a, mat, label, F)
    # belvedere (piso da praca), da calcada da Paulista ate o fundo
    front, back = s * 16.5, -s * 52.0
    mb(0, (front + back) / 2, 0.0, 92, abs(front - back), 0.05, 'M_Belvedere', 'MASP_Belvedere')
    mb(0, back + (-s) * -0.15, 0.0, 92, 0.3, 1.1, 'M_Concreto', 'MASP_MuretaFundo')
    # 4 pilares 4.0 x 2.5 m, 21.25 m acima da praca; vao livre de 70 m entre faces (OSM: 78 m total)
    for su_ in (-1, 1):
        for sv_ in (-1, 1):
            mb(su_ * 37.0, sv_ * 8.75, 0.0, 4.0, 2.5, 21.25, 'M_MASP_Vermelho', 'MASP_Pilar')
    # 2 vigas de cobertura 2.5 x 3.5 m, 78 m de comprimento, topo a 24.75 m
    for sv_ in (-1, 1):
        mb(0, sv_ * 8.75, 21.25, 78.0, 2.5, 3.5, 'M_MASP_Vermelho', 'MASP_VigaCobertura')
    # caixa de vidro 70 x 30 m entre os pilares, de 8.0 a 21.25 m
    mb(0, 0, 8.0, 70.0, 30.0, 0.6, 'M_Concreto', 'MASP_LajeInferior')
    mb(0, 0, 8.6, 69.6, 29.6, 12.0, 'M_MASP_Vidro', 'MASP_Vidro')
    mb(0, 0, 14.0, 70.05, 30.05, 0.45, 'M_MASP_Caixilho', 'MASP_LinhaPiso2')
    mb(0, 0, 20.6, 70.0, 30.0, 0.65, 'M_Concreto', 'MASP_Cobertura')
    # caixilhos verticais a cada 1.75 m
    k = -35.0
    while k <= 35.01:
        for sv_ in (-1, 1):
            mb(k, sv_ * 14.86, 8.6, 0.12, 0.2, 12.0, 'M_MASP_Caixilho')
        k += 1.75
    k = -15.0
    while k <= 15.01:
        for su_ in (-1, 1):
            mb(su_ * 34.86, k, 8.6, 0.2, 0.12, 12.0, 'M_MASP_Caixilho')
        k += 1.875
    # escada / elevador sob o vao (bloco simples)
    mb(-6.0, 0.0, 0.0, 9.0, 3.2, 8.0, 'M_Concreto', 'MASP_Escada')
    log('MASP montado; Paulista do lado s=%d' % s)

def look(p, t):
    return unreal.MathLibrary.find_look_at_rotation(V(*p), V(*t))

def view_points():
    C, U, W, s, a = masp_frame()
    def Q(u, v, z): x, y = P(u, v * s); return (x, y, z)
    return {
        'rua':    (Q(-38, 58, 1.7), Q(0, 0, 13.0), 80.0),   # calcada do Trianon, olhando o MASP em 3/4
        'frente': (Q(0, 46, 1.6), Q(0, 0, 11.0), 90.0),     # de frente, atravessando a Paulista
        'vao':    (Q(-20, 10, 1.6), Q(25, -30, 4.0), 90.0),  # sob o vao livre, olhando o belvedere
        'aereo':  (Q(-150, 170, 95.0), Q(0, 0, 10.0), 60.0),
    }

STATE = {'t0': time.time(), 'phase': 'wait', 'queue': [], 'cap': None, 'rt': None, 'handle': None}

def setup_capture():
    world = esub.get_editor_world()
    rt = unreal.RenderingLibrary.create_render_target2d(world, 1600, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cap = asub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 200))
    cc = cap.capture_component2d
    for k, v in (('texture_target', rt), ('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR),
                 ('capture_every_frame', True), ('always_persist_rendering_state', True), ('fov_angle', 80.0)):
        try: cc.set_editor_property(k, v)
        except Exception as e: log('cap prop', k, e)
    STATE['cap'], STATE['rt'] = cap, rt

def schedule(start):
    vp = view_points(); q = []; t = start
    for rnd in ('a', 'b'):
        for name, (p, tg, fov) in vp.items():
            q.append((t, 'move', name, p, tg, fov)); q.append((t + 9, 'shot', name + '_' + rnd))
            t += 14
        t += 50
    q.append((t, 'finish'))
    STATE['queue'] = q

def tick(dt):
    try:
        el = time.time() - STATE['t0']
        if STATE['phase'] == 'wait' and el > 20:
            STATE['phase'] = 'building'
            build()
            setup_capture()
            schedule(time.time() - STATE['t0'] + 45)
            STATE['phase'] = 'shots'
            return
        if STATE['phase'] != 'shots': return
        while STATE['queue'] and STATE['queue'][0][0] <= el:
            item = STATE['queue'].pop(0)
            if item[1] == 'move':
                _, _, name, p, tg, fov = item
                rot = look(p, tg)
                STATE['cap'].set_actor_location_and_rotation(V(*p), rot, False, False)
                STATE['cap'].capture_component2d.set_editor_property('fov_angle', fov)
                esub.set_level_viewport_camera_info(V(*p), rot)
            elif item[1] == 'shot':
                name = item[2]
                world = esub.get_editor_world()
                unreal.RenderingLibrary.export_render_target(world, STATE['rt'], SHOTS, 'cap_' + name + '.png')
                log('shot', name)
            elif item[1] == 'finish':
                p, tg, fov = view_points()['rua']
                esub.set_level_viewport_camera_info(V(*p), look(p, tg))
                asub.destroy_actor(STATE['cap'])
                lsub.save_current_level()
                with open(SHOTS + '/done.txt', 'w') as f: f.write('ok')
                log('fim')
                unreal.unregister_slate_post_tick_callback(STATE['handle'])
                STATE['phase'] = 'done'
    except Exception:
        log('ERRO', traceback.format_exc())
        with open(SHOTS + '/done.txt', 'w') as f: f.write('erro')
        STATE['phase'] = 'done'
        try: unreal.unregister_slate_post_tick_callback(STATE['handle'])
        except Exception: pass

log('script iniciado')
STATE['handle'] = unreal.register_slate_post_tick_callback(tick)
