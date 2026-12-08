# Tools/unreal/paulista — Avenida Paulista no Unreal (da Consolação ao Paraíso)

Scripts que montam a Avenida Paulista inteira no Unreal Engine 5.8, em duas versões: **v3**, volumes simples com cores sólidas (nível `/Game/Umbral/Testes/L_Paulista`), e **v4**, plantas reais da camada unificada (GeoSampa), fachadas com janelas, árvores em posição real e formas por espécie (nível `/Game/Umbral/Testes/L_Paulista_v4`). Explicação, imagens e fontes: **[docs/mapeamento/TESTE-PAULISTA.md](../../../docs/mapeamento/TESTE-PAULISTA.md)** ([English](../../../docs/mapeamento/TESTE-PAULISTA.en.md)).

> **A v4 ainda não foi testada no Unreal.** O computador de teste ficou offline no meio da execução. A v3 rodou.

| Arquivo | Onde roda | O que faz |
|---|---|---|
| `fetch_osm_tiles.py` | Python 3 | Baixa do OpenStreetMap (Overpass) o eixo da avenida (`eixo_paulista.json`), os blocos do corredor (`osm-tiles/`) e, com `--extra`, árvores e endereços (`osm_extra.json`). |
| `prep_paulista.py` | Python 3 + shapely, numpy | v3: junta os blocos em `paulista_scene.json` (caixas orientadas, ruas, parques, árvores, vistas). |
| `coleta.py` | Python 3 (Windows) | v4: recorta o corredor da camada unificada de edificações (`<assets>\unificada`, só leitura) e baixa do WFS do GeoSampa as camadas de árvores e de cobertura vegetal. |
| `prep_v4.py` | Python 3 + numpy, shapely, pyproj | v4: gera as malhas `glb` dos prédios, ruas, calçadas, canteiro e parques (uma de prédios e uma de ruas por quadrado de 400 m) e `v4_scene.json` (árvores, lanchonete, vistas, referencial do MASP). |
| `trees_v4.py` | Python 3 + numpy | v4: gera as árvores procedurais (`glb`), 9 espécies com 2 variantes cada. |
| `glbtools.py` | Python 3 | Malha e escrita de `glb` usadas por `prep_v4.py` e `trees_v4.py`. |
| `paleta_fallback.json` | dados | Paleta de cores de reserva para fachadas e telhados (proposta, não conferida em campo). |
| `v3_build.py` | UnrealEditor | Monta o nível `L_Paulista` (v3) e tira as capturas. |
| `v4_build.py` | UnrealEditor | Monta o nível `L_Paulista_v4` (v4): importa os `glb`, calibra eixos e escala, instancia as árvores, monta a lanchonete e o MASP detalhado, e tira as capturas. |
| `init_unreal.py` | UnrealEditor (dispatcher) | Copie para `<projeto>\Content\Python\init_unreal.py`. Roda `v3_build.py` se existir `v3.flag`, ou `v4_build.py` se existir `v4.flag`. Também aceita as flags do teste do MASP. |
| `run_paulista.ps1` | PowerShell (Windows) | Copia scripts e dados para a pasta de trabalho, instala o dispatcher e inicia o vigia. `-Version v3` ou `v4`, `-Mode full` ou `safe`. |
| `watchdog_paulista.ps1` | PowerShell (Windows) | Vigia: fecha o editor, reabre com a flag, espera terminar e tenta o modo seguro se o editor cair. |

## Pastas e caminhos

- **Pasta de trabalho**: flags, scripts do editor, dados copiados, logs e capturas. Fica **fora do repositório**. Padrão: `masp-teste` ao lado da pasta do projeto. Mude com `-WorkDir` ou com a variável de ambiente `UMBRAL_MASP_DIR`.
- **Pasta de dados** (`--data`, `-DataDir`): onde ficam os extratos baixados e o que foi gerado. Também fora do repositório. Variável `UMBRAL_PAULISTA_DADOS`.
- **Projeto**: padrão `Umbral.uproject` na raiz do repositório (`-Project`). **Engine**: padrão `C:\Program Files\Epic Games\UE_5.8` (`-Engine`).
- A camada unificada de edificações fica em `<assets>\unificada` (`--assets`, variável `UMBRAL_ASSETS_DIR`).

## Por que a flag

`-ExecutePythonScript` fecha o editor quando o script termina. Com o dispatcher em `Content\Python\init_unreal.py`, o editor roda o script ao abrir e **continua aberto** no nível.

## Cuidados

- `Content/` é local: o dispatcher instalado e os níveis gerados não vão para o Git.
- Os plugins *Python Editor Script Plugin* e *Editor Scripting Utilities* são ligados só localmente no `Umbral.uproject`. Não commite essa mudança.
- Não commite os extratos do OpenStreetMap e do GeoSampa, as malhas `glb` geradas nem os arquivos de cena (`paulista_scene.json`, `v4_scene.json`).
- Se já existir um `init_unreal.py` em `Content\Python`, o `run_paulista.ps1` guarda uma cópia `init_unreal.py.bak-<data>` antes de substituir.

## Fontes

- **Prefeitura do Município de São Paulo — GeoSampa**, CC BY-SA 4.0 (edificações, árvores, cobertura vegetal).
- **OpenStreetMap**, © colaboradores do OpenStreetMap, ODbL 1.0.

---

**English:** scripts that build the whole Avenida Paulista (Consolação to Paraíso) in Unreal Engine 5.8, in two versions: **v3**, simple volumes with solid colours (level `L_Paulista`, it ran), and **v4**, real footprints from the unified layer (GeoSampa), windowed facades, trees at real positions and species shapes (level `L_Paulista_v4`, **not yet tested in Unreal**). `fetch_osm_tiles.py` downloads the OSM corridor; `coleta.py` clips the unified layer and the GeoSampa tree layers; `prep_paulista.py` / `prep_v4.py` / `trees_v4.py` prepare the scenes and meshes; `run_paulista.ps1` installs the flag-driven `init_unreal.py` dispatcher and starts the watchdog. Working folders and data stay outside Git. Details: [TESTE-PAULISTA.en.md](../../../docs/mapeamento/TESTE-PAULISTA.en.md).
