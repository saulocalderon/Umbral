# 1brau - dispatcher do teste visual do MASP (Unreal Engine 5.8).
# O Unreal executa <projeto>/Content/Python/init_unreal.py sozinho quando o editor abre
# (com o plugin PythonScriptPlugin ligado). Nao use -ExecutePythonScript: ele fecha o editor
# ao terminar o script.
#
# Copie (ou crie um link para) este arquivo em <projeto>/Content/Python/init_unreal.py.
# Content/ fica fora do Git.
#
# Ele so faz alguma coisa se existir uma flag na pasta de trabalho:
#   RUN_MASP.flag    -> roda build_masp.py  (monta /Game/Umbral/Testes/L_MASP e tira capturas)
#   SHOTS_MASP.flag  -> roda shots_masp.py  (4 capturas do viewport do nivel ja montado)
# A flag e renomeada para <flag>.used-<hora> antes de rodar, para nao repetir na proxima abertura.
#
# Pasta de trabalho (fora do repositorio): variavel de ambiente UMBRAL_MASP_DIR, ou o caminho
# escrito em Content/Python/umbral_masp_dir.txt, ou <pasta do projeto>/../masp-teste.
import os
import time
import traceback

_JOBS = (('RUN_MASP.flag', 'build_masp.py'), ('SHOTS_MASP.flag', 'shots_masp.py'))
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


def _consume(flag):
    try:
        os.rename(flag, '%s.used-%d' % (flag, int(time.time())))
    except Exception:
        pass


_wd = _work_dir()
for _flag_name, _script_name in _JOBS:
    _flag = os.path.join(_wd, _flag_name)
    if not os.path.exists(_flag):
        continue
    _consume(_flag)
    _script = os.path.join(_wd, _script_name)
    os.environ['UMBRAL_MASP_DIR'] = _wd.replace('\\', '/')
    try:
        with open(_script, encoding='utf-8') as f:
            _src = f.read()
        exec(compile(_src, _script, 'exec'), {'__name__': 'masp_job', '__file__': _script})
    except Exception:
        try:
            with open(os.path.join(_wd, 'dispatch_error.txt'), 'a', encoding='utf-8') as e:
                e.write(time.strftime('%H:%M:%S ') + traceback.format_exc() + '\n')
        except Exception:
            pass
    break
