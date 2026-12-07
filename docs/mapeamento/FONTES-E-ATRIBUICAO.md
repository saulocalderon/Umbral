🇧🇷 Português · [Plano](PLANO.md) · [English plan](PLAN.en.md)

# Fontes de dados e atribuição

Licenças verificadas em dezembro de 2026. O **código** do 1 Umbral é MIT. Os **dados** de cada fonte seguem a licença própria, que vale também para o que for derivado deles (malhas, plantas, alturas). Antes de republicar qualquer recorte, confira de novo a licença na fonte.

## Resumo

| Fonte | O que tem | Licença | Uso no 1 Umbral |
|---|---|---|---|
| **GeoSampa — edificações** (`geoportal:edificacao`, WFS) | ~2,8 milhões de plantas de edificações com altura medida, município inteiro | **CC BY-SA 4.0** (Prefeitura de São Paulo, processo SEI 6066.2020/0003044-4) | **Pode entrar no jogo**, com atribuição. Tudo que for derivado (malhas, camadas) fica em **CC BY-SA 4.0**. |
| GeoSampa — limites, favelas, lotes, calçadas, árvores, MDT/MDS | Subprefeituras, distritos, favelas (HABISP), quadras, relevo etc. | CC BY-SA 4.0 (mesma política do GeoSampa; conferir cada camada) | Pode entrar, com atribuição. |
| **OpenStreetMap** | Ruas, vielas, nomes, marcos, plantas e alturas (parciais) | **ODbL 1.0** | Pode entrar. A base derivada fica em ODbL; o jogo (obra produzida) leva o crédito. |
| **Google Open Buildings v3** | Plantas detectadas por satélite (sem altura) | CC BY 4.0 **ou** ODbL, à escolha | Pode entrar, para tapar lacunas (favelas). Crédito: Google. |
| **Google Open Buildings 2.5D Temporal** | Presença, contagem fracionada e altura de construções por ano (2016–2023), a partir do Sentinel-2, resolução efetiva ~4 m; cobre a América Latina | CC BY 4.0 **ou** ODbL, à escolha (citar W. Sirko et al., arXiv:2310.11622) | Pode entrar como estimativa de altura e ocupação nas favelas; não dá plantas. |
| **Microsoft Global ML Building Footprints** | Plantas por satélite, algumas com altura estimada | CDLA Permissive 2.0 | Pode entrar, para comparação e lacunas. |
| Copernicus DEM GLO-30 | Relevo global de 30 m | Licença Copernicus (uso livre com atribuição) | Pode entrar como relevo alternativo. |
| Poly Haven / ambientCG | Texturas, céus (HDRI), modelos | CC0 | Pode entrar sem restrição. |
| **LiDAR M3DC / PMSP na AWS** (`pmsp-lidar`, levantamento 2017) | Nuvem de pontos da cidade inteira | **GPL-3.0** | **Só referência.** A GPL entra em conflito com o MIT e com a EULA do Unreal se virar malha do jogo. |
| Repositório GitHub `geoinfo-smdu/M3DC` | Visualizador web (fork do Potree) | Texto BSD-2 do Potree no LICENSE (GitHub mostra "Other") | O **código** é BSD; os **dados** seguem a licença do LiDAR (GPL). Referência. |
| ArcGIS "São Paulo Edifícios 3D" (item 5ea54aad…) | 2,8 milhões de prédios gerados do GeoSampa (2020) | Sem licença declarada (conta comunitária) | **Só referência.** Use o GeoSampa direto. |
| Cesium ion (World Terrain, OSM Buildings) | Relevo e prédios em streaming | Termos próprios; plano Community não comercial | Só visualização no editor. Não baixar nem redistribuir. Token fica na máquina, nunca no Git. |
| Google Photorealistic 3D Tiles | Cidade fotográfica em 3D | Termos do Google Maps Platform | **Só referência visual.** Proibido copiar, guardar em cache, decalcar ou redistribuir. |
| Fab / City Sample / MetaHuman (Epic) | Assets prontos | EULA da Epic | Podem ir no jogo empacotado, **nunca** no repositório público. |

## Camadas separadas (no disco, fora do Git)

Cada fonte fica em pasta própria em `D:\UmbralAssets\mapa-sp`: `geosampa\` (CC BY-SA 4.0), `camadas\google-open-buildings\` (CC BY 4.0 ou ODbL), `camadas\google-open-buildings-temporal\` (idem), `camadas\osm\` (ODbL). Os arquivos de contagem por favela (`cobertura-favelas.csv`) trazem apenas números.

## Regra de separação

CC BY-SA (GeoSampa) e ODbL (OSM) são licenças "compartilha-igual" diferentes e **não podem ser misturadas no mesmo banco de dados** sem autorização. Por isso:

- camadas derivadas do GeoSampa ficam em arquivos próprios, com crédito "PMSP / GeoSampa — CC BY-SA 4.0";
- camadas derivadas do OSM ficam em arquivos próprios, com crédito "© colaboradores do OpenStreetMap — ODbL";
- o jogo pode **usar as duas lado a lado** (por exemplo, prédios do GeoSampa e ruas do OSM), cada uma com o seu crédito.

## Textos de crédito (para a tela de créditos do jogo e a documentação)

- Edificações e limites: **Prefeitura do Município de São Paulo — GeoSampa**, licença CC BY-SA 4.0. https://geosampa.prefeitura.sp.gov.br
- Ruas e mapa: **© colaboradores do OpenStreetMap**, licença ODbL 1.0. https://www.openstreetmap.org/copyright
- Plantas e estimativas complementares: **Google Open Buildings v3 e 2.5D Temporal** (CC BY 4.0; Sirko et al., arXiv:2310.11622) e **Microsoft Global ML Building Footprints** (CDLA Permissive 2.0), quando usados.
- Texturas e céus: Poly Haven e ambientCG (CC0) — crédito opcional, mas fazemos.
