# Tools/unreal/masp-teste — teste visual do MASP no Unreal

Scripts que montam o nível de teste `/Game/Umbral/Testes/L_MASP` no Unreal Engine 5.8: o MASP nas medidas publicadas e os vizinhos (prédios, ruas, parques, árvores) do OpenStreetMap. Explicação, imagem e fontes: **[docs/mapeamento/TESTE-MASP.md](../../../docs/mapeamento/TESTE-MASP.md)** ([English](../../../docs/mapeamento/TESTE-MASP.en.md)).

| Arquivo | Onde roda | O que faz |
|---|---|---|
| `overpass_masp.ql` | Overpass API | Consulta que baixa o entorno do MASP (prédios, ruas, parques) em JSON. |
| `prep_scene.py` | Python 3 + shapely | Converte o extrato Overpass (`osm.json`) em `scene.json`: caixas orientadas em metros, numa origem local no MASP. |
| `init_unreal.py` | UnrealEditor (dispatcher) | Copie para `<projeto>\Content\Python\init_unreal.py`. Quando o editor abre, roda `build_masp.py` se existir `RUN_MASP.flag`, ou `shots_masp.py` se existir `SHOTS_MASP.flag`, na pasta de trabalho. |
| `build_masp.py` | UnrealEditor | Cria o nível `L_MASP`: MASP, vizinhos, ruas, árvores, luz, e capturas em `shots\`. |
| `shots_masp.py` | UnrealEditor | Abre o `L_MASP` e tira 4 capturas do viewport (1920x1080) em `shots_vp\`. |
| `run_masp.ps1` | PowerShell (Windows) | Copia os scripts para a pasta de trabalho, instala o dispatcher, cria a flag e abre o editor. `-Mode build`, `shots` ou `install`. |

## Pastas e caminhos

- **Pasta de trabalho**: guarda as flags, `scene.json`, logs e capturas. Fica **fora do repositório**. Padrão: `masp-teste` ao lado da pasta do projeto. Mude com `-WorkDir` ou com a variável de ambiente `UMBRAL_MASP_DIR`.
- **Projeto**: padrão `Umbral.uproject` na raiz do repositório. Mude com `-Project`.
- **Engine**: padrão `C:\Program Files\Epic Games\UE_5.8`. Mude com `-Engine`.
- O dispatcher descobre a pasta de trabalho por `UMBRAL_MASP_DIR`, depois por `Content\Python\umbral_masp_dir.txt` (escrito pelo `run_masp.ps1`) e por último usa o padrão acima.

## Por que a flag

`-ExecutePythonScript` fecha o editor quando o script termina. Com o dispatcher em `Content\Python\init_unreal.py`, o editor roda o script ao abrir e **continua aberto** no nível, pronto para você andar pela cena.

## Cuidados

- `Content/` é local: o dispatcher instalado e o nível gerado não vão para o Git.
- Os plugins *Python Editor Script Plugin* e *Editor Scripting Utilities* são ligados só localmente no `Umbral.uproject`. Não commite essa mudança.
- Não commite `osm.json` nem `scene.json` (dados do OpenStreetMap, ODbL).
- Se já existir um `init_unreal.py` em `Content\Python`, o `run_masp.ps1` guarda uma cópia `init_unreal.py.bak-<data>` antes de substituir.

---

**English:** scripts that build the `/Game/Umbral/Testes/L_MASP` test level in Unreal Engine 5.8 (MASP at its published dimensions plus OSM neighbours). `prep_scene.py` turns an Overpass extract into `scene.json`; `run_masp.ps1` installs the `init_unreal.py` dispatcher into `Content\Python`, sets a flag (`RUN_MASP.flag` to build, `SHOTS_MASP.flag` for screenshots) and opens the editor, which keeps running afterwards. The working folder, `Content/` and the OSM data stay outside Git. Details: [TESTE-MASP.en.md](../../../docs/mapeamento/TESTE-MASP.en.md).
