# Tools/city — scripts de mapeamento de São Paulo

Scripts pequenos (licença MIT, como o resto do código) que baixam e organizam os dados abertos da cidade. **Os dados não vão para o Git**: ficam fora do repositório (por exemplo `D:\UmbralAssets\mapa-sp`). Veja o plano em [`docs/mapeamento/PLANO.md`](../../docs/mapeamento/PLANO.md) e as licenças em [`docs/mapeamento/FONTES-E-ATRIBUICAO.md`](../../docs/mapeamento/FONTES-E-ATRIBUICAO.md).

| Script | O que faz | Dados gerados (licença dos dados) |
|---|---|---|
| `geosampa_inventario.py` | Baixa todas as edificações do município pelo WFS do GeoSampa (camada `geoportal:edificacao`, ~2,8 milhões, com altura), mais subprefeituras, distritos e favelas; separa por subprefeitura (`.geojsonl.gz`) e gera estatísticas por subprefeitura e por favela. Retoma de onde parou. | CC BY-SA 4.0 — PMSP / GeoSampa |
| `geosampa_tabela.py` | Lê as estatísticas geradas pelo inventário e escreve `tabela-subprefeituras.md` (tabela por subprefeitura e maiores lacunas em favelas). | CC BY-SA 4.0 — PMSP / GeoSampa |
| `geosampa_reatribuir.py` | Reatribui cada edificação à subprefeitura/distrito/favela com os limites **sem simplificar** (shapely), sinaliza alturas suspeitas e regera as estatísticas. | CC BY-SA 4.0 — PMSP / GeoSampa |
| `alturas_conferir.py` | Confere alturas: sinaliza valores impossíveis (`correcoes-alturas-geosampa.csv`, só GeoSampa) e compara com as torres mais altas e com o OSM (`conferencia-alturas-osm.csv`, arquivo ODbL separado). Não altera os dados de origem. | CC BY-SA 4.0 e ODbL, em arquivos separados |
| `osm_predios.py` | Extrai os prédios do OSM de um `.pbf` da Geofabrik (centroide, área, altura) para um retângulo. | ODbL 1.0 |
| `google_ob_filtrar.py` | Lê o Google Open Buildings v3 em streaming e guarda só o retângulo de São Paulo. | CC BY 4.0 ou ODbL — Google |
| `favelas_temporal.py` | Estima construções, área construída e altura média dentro de cada favela com o Google Open Buildings 2.5D Temporal (Sentinel-2, 2016–2023), lendo só as janelas necessárias dos GeoTIFFs na nuvem. | CC BY 4.0 ou ODbL — Google |
| `favelas_contagens.py` | Compara, por favela, quantas construções cada fonte enxerga (GeoSampa, OSM, Microsoft, Google, Google 2.5D) contra os domicílios da camada HABISP. | só números (contagens) |
| `osm_baixar.py` | Baixa um retângulo do OpenStreetMap em ladrilhos (API 0.6) e gera `buildings.geojson`, `roads.geojson` e `contagem.json`. | ODbL 1.0 — © colaboradores do OpenStreetMap |
| `camada_unificada.py` | Junta GeoSampa (cidade formal) e Google Open Buildings v3 ≥ 0,70 (dentro das favelas, GeoSampa tem prioridade), com `fonte`, alturas corrigidas e parâmetros de preenchimento procedural por favela; um arquivo por subprefeitura. | CC BY-SA 4.0 (resultado) |

Requisitos: Python 3.9+ e `numpy` (os scripts de reatribuição e de favelas também pedem `shapely` 2.x e `pyproj`; `rasterio` e `pandas` para `favelas_temporal.py` e `favelas_contagens.py`; `osmium` para `osm_predios.py`) (o Python que vem com o Blender serve: `D:\Apps\Blender\5.3\python\bin\python.exe`).

```powershell
python Tools\city\geosampa_inventario.py --out D:\UmbralAssets\mapa-sp
python Tools\city\osm_baixar.py --bbox -46.665,-23.575,-46.640,-23.555 --out D:\UmbralAssets\osm\paulista
```

Regra de ouro: **não misture** em um mesmo arquivo dados do GeoSampa (CC BY-SA) com dados do OSM (ODbL). As duas licenças são "compartilha-igual" e não são compatíveis entre si sem autorização. Cada camada derivada fica separada e com a sua atribuição.

---

**English:** small MIT-licensed scripts that download and organise São Paulo open data. Data never goes into Git. `geosampa_inventario.py` fetches every building in the city from the GeoSampa WFS (CC BY-SA 4.0, credit "PMSP / GeoSampa") and splits it by subprefeitura with stats; `osm_baixar.py` fetches an OpenStreetMap bbox (ODbL). Keep GeoSampa-derived and OSM-derived layers in separate files.
