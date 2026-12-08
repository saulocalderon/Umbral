# 1brau - dispatcher dos testes da Av. Paulista no Unreal Engine 5.8.
# O Unreal executa <projeto>/Content/Python/init_unreal.py sozinho quando o editor abre (com o plugin
# PythonScriptPlugin ligado). Nao use -ExecutePythonScript: ele fecha o editor ao terminar o script.
#
# Copie este arquivo para <projeto>/Content/Python/init_unreal.py (Content/ fica fora do Git).
# Ele so faz alguma coisa se existir uma flag na pasta de trabalho:
#   v3.flag  -> roda v3_build.py  (Paulista em volumes simples, estilo do primeiro rascunho do MASP)
#   v4.flag  -> roda v4_build.py  (Paulista com plantas reais, fachadas, arvores; AINDA NAO TESTADO no Unreal)
#   RUN_MASP.flag / SHOTS_MASP.flag -> teste do MASP (compativel com Tools/unreal/masp-teste)
# Conteudo da flag: 'full' (padrao) ou 'safe' (sem Lumen, depois de um travamento).
# A flag e renomeada para <flag>.used-<hora> antes de rodar, para nao repetir na proxima abertura.
#
# Pasta de trabalho (fora do repositorio): variavel de ambiente UMBRAL_MASP_DIR, ou o caminho escrito
# em Content/Python/umbral_masp_dir.txt, ou <pasta do projeto>/../masp-teste.
import os
import time
import traceback

_JOBS = (('v3.flag', 'v3_build.py'), ('v4.flag', 'v4_build.py'),
         ('RUN_MASP.flag', 'build_masp.py'), ('SHOTS_MASP.flag', 'shots_masp.py'))   # teste do MASP (Tools/unreal/masp-teste)
_HERE = os.path.dirname(os.path.abspath(__file__))


def _work_dir():
    env = os.environ.get('UMBRAL_MASP_DIR', '').strip().strip('"')
    if env:
        return os.path.abspath(env)
    side = os.path.join(_HERE, 'umbral_masp_dir.txt')
    if os.path.isfile(side):
        with open(side, encoding='utf-8') as f:
            p = f.read().strip().strip('"')
        if p:
            return os.path.abspath(p)
    # Content/Python -> Content -> projeto -> pasta acima do projeto
    return os.path.abspath(os.path.join(_HERE, '..', '..', '..', 'masp-teste'))


_wd = _work_dir()
for _flag_name, _script_name in _JOBS:
    _flag = os.path.join(_wd, _flag_name)
    if not os.path.exists(_flag):
        continue
    try:
        with open(_flag, encoding='utf-8') as f:
            _mode = f.read().strip() or 'full'
    except Exception:
        _mode = 'full'
    try:
        os.rename(_flag, '%s.used-%d' % (_flag, int(time.time())))
    except Exception:
        pass
    os.environ['UMBRAL_MASP_DIR'] = _wd.replace('\\', '/')
    _script = os.path.join(_wd, _script_name)
    try:
        with open(_script, encoding='utf-8') as f:
            _src = f.read()
        exec(compile(_src, _script, 'exec'), {'MODE': _mode, '__name__': 'paulista_job', '__file__': _script})
    except Exception:
        try:
            with open(os.path.join(_wd, 'dispatch_error.txt'), 'a', encoding='utf-8') as e:
                e.write(time.strftime('%H:%M:%S ') + traceback.format_exc() + '\n')
        except Exception:
            pass
    break
