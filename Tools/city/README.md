# Tools/city — scripts de mapeamento de São Paulo

Scripts pequenos (licença MIT, como o resto do código) que baixam e organizam os dados abertos da cidade. **Os dados não vão para o Git**: ficam fora do repositório (por exemplo `D:\UmbralAssets\mapa-sp`). Veja o plano em [`docs/mapeamento/PLANO.md`](../../docs/mapeamento/PLANO.md) e as licenças em [`docs/mapeamento/FONTES-E-ATRIBUICAO.md`](../../docs/mapeamento/FONTES-E-ATRIBUICAO.md).

| Script | O que faz | Dados gerados (licença dos dados) |
|---|---|---|
| `geosampa_inventario.py` | Baixa todas as edificações do município pelo WFS do GeoSampa (camada `geoportal:edificacao`, ~2,8 milhões, com altura), mais subprefeituras, distritos e favelas; separa por subprefeitura (`.geojsonl.gz`) e gera estatísticas por subprefeitura e por favela. Retoma de onde parou. | CC BY-SA 4.0 — PMSP / GeoSampa |
| `geosampa_tabela.py` | Lê as estatísticas geradas pelo inventário e escreve `tabela-subprefeituras.md` (tabela por subprefeitura e maiores lacunas em favelas). | CC BY-SA 4.0 — PMSP / GeoSampa |
| `osm_baixar.py` | Baixa um retângulo do OpenStreetMap em ladrilhos (API 0.6) e gera `buildings.geojson`, `roads.geojson` e `contagem.json`. | ODbL 1.0 — © colaboradores do OpenStreetMap |

Requisitos: Python 3.9+ e `numpy` (o Python que vem com o Blender serve: `D:\Apps\Blender\5.3\python\bin\python.exe`).

```powershell
python Tools\city\geosampa_inventario.py --out D:\UmbralAssets\mapa-sp
python Tools\city\osm_baixar.py --bbox -46.665,-23.575,-46.640,-23.555 --out D:\UmbralAssets\osm\paulista
```

Regra de ouro: **não misture** em um mesmo arquivo dados do GeoSampa (CC BY-SA) com dados do OSM (ODbL). As duas licenças são "compartilha-igual" e não são compatíveis entre si sem autorização. Cada camada derivada fica separada e com a sua atribuição.

---

**English:** small MIT-licensed scripts that download and organise São Paulo open data. Data never goes into Git. `geosampa_inventario.py` fetches every building in the city from the GeoSampa WFS (CC BY-SA 4.0, credit "PMSP / GeoSampa") and splits it by subprefeitura with stats; `osm_baixar.py` fetches an OpenStreetMap bbox (ODbL). Keep GeoSampa-derived and OSM-derived layers in separate files.
