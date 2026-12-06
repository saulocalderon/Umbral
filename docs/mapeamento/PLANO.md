🇧🇷 Português | 🇺🇸 [English](PLAN.en.md) · [Roadmap](../../ROADMAP.md) · [Fontes e atribuição](FONTES-E-ATRIBUICAO.md)

# Plano de mapeamento da cidade de São Paulo

**Etapa 1 do [roadmap](../../ROADMAP.md): mapear a cidade inteira, do jeito que ela é.** Todos os prédios, casas, ruas, vielas e marcos das 32 subprefeituras, do centro às periferias e favelas. Só depois disso vêm os padrões de aparência (Etapa 2) e o nascimento ponderado (Etapa 3).

## 1. Fontes de dados

Detalhes e textos de crédito em [FONTES-E-ATRIBUICAO.md](FONTES-E-ATRIBUICAO.md).

| Fonte | Conteúdo | Licença | Veredito |
|---|---|---|---|
| **GeoSampa** (Prefeitura de SP) — WFS `geoportal:edificacao` | 2.817.745 edificações, planta + altura medida (`qt_altura_edificacao`), coordenadas SIRGAS 2000 / UTM 23S (EPSG:31983) | CC BY-SA 4.0 | **Base principal dos prédios. Pode entrar no jogo.** |
| GeoSampa — outras camadas | subprefeitura, distrito_municipal, favelas/núcleos/loteamentos/cortiços (HABISP), lotes, calçadas, árvores, MDT/MDS 2020 | CC BY-SA 4.0 (conferir por camada) | Pode entrar. |
| **OpenStreetMap** | ruas, vielas, nomes, marcos, pontos de interesse | ODbL 1.0 | **Base das ruas e nomes. Pode entrar.** |
| Google Open Buildings v3 / Microsoft Building Footprints | plantas por satélite | CC BY 4.0 ou ODbL / CDLA Permissive 2.0 | Pode entrar, para tapar lacunas (favelas). |
| LiDAR M3DC (AWS `pmsp-lidar`, 2017) | nuvem de pontos da cidade | GPL-3.0 | **Só referência** (conflita com MIT e com a EULA do Unreal). |
| ArcGIS "São Paulo Edifícios 3D" | prédios do GeoSampa reempacotados | sem licença | Só referência. |
| Cesium ion / Google 3D Tiles | streaming 3D | termos próprios | Só visualização no editor; nada copiado. |

**Importante:** o levantamento 3D da Prefeitura é de 2017 (com voo e perfilamento novo em 2020). Prédios construídos depois podem faltar, e favelas mudam rápido. O mapa representa a cidade física.

## 2. O que entra no jogo e o que é só referência

- **Entra:** plantas e alturas do GeoSampa (CC BY-SA), ruas e nomes do OSM (ODbL), plantas complementares do Open Buildings/Microsoft, relevo do MDT do GeoSampa ou do Copernicus, texturas CC0.
- **Só referência (olhar, nunca copiar):** LiDAR GPL, Google 3D Tiles, Cesium World Terrain/OSM Buildings, camada do ArcGIS, fotos do Street View, modelos de Sketchfab/CGTrader sem licença livre.
- **Nunca no repositório público:** dados baixados (grandes ou com licença compartilha-igual), assets da Epic/Fab/MetaHuman, tokens e chaves.

## 3. Pipeline

1. **Baixar** (scripts em [`Tools/city`](../../Tools/city/README.md)):
   - `geosampa_inventario.py` baixa as 2,8 milhões de edificações pelo WFS, em páginas de 20 mil, retomando se cair;
   - baixa também subprefeituras, distritos e favelas;
   - `osm_baixar.py` (ou um extrato `.pbf` da Geofabrik para a cidade toda) traz as ruas e os nomes.
2. **Organizar:** cada prédio recebe subprefeitura, distrito e favela (ponto-em-polígono pelo centroide) e vai para um arquivo por subprefeitura (`.geojsonl.gz`), fora do Git.
3. **Medir:** estatísticas por subprefeitura (quantidade, quantos têm altura, mediana e máxima, prédios ≥ 30/50/100 m) e por favela (prédios por hectare, taxa de ocupação) para achar lacunas.
4. **Completar lacunas:** comparar favelas com Open Buildings/Microsoft/OSM; mapeamento coletivo em campo onde nenhum dado aberto mostra as vielas.
5. **Gerar no Unreal:** converter para o sistema local (origem perto da Praça Oswaldo Cruz), extrudar plantas com PCG em células do World Partition, com Nanite e HLOD; relevo do MDT; marcos modelados à mão.
6. **Padrões (Etapa 2):** a partir das estatísticas, definir tipos de fachada, materiais e densidade por região.

Volume estimado: os arquivos por subprefeitura somam algumas centenas de MB comprimidos. O notebook de referência (RTX 3070, 32 GB) só carrega a região perto do jogador; a cidade nunca fica toda na memória.

## 4. Cobertura por subprefeitura

O inventário municipal está sendo gerado; a tabela por subprefeitura (quantidade de prédios, com altura, mediana e máxima, e lacunas em favelas) entra aqui assim que ele terminar.

Já mapeado em detalhe (OSM, dezembro de 2026), no corredor da Paulista até Heliópolis:

| Trecho | Prédios (OSM) | Com altura | Mediana / máx. | Observação |
|---|---:|---:|---|---|
| Paulista | 11.695 | 11.380 | 7,5 m / 132 m | 932 prédios ≥ 50 m |
| Paraíso – Vila Mariana | 18.755 | 18.176 | 6,2 m | |
| Ipiranga | 20.889 | 20.250 | 4,6 m | |
| Sacomã – Heliópolis | 4.137 | 3.474 | 4,1 m | OSM muito incompleto nas vielas: usar GeoSampa |

Zonas da cidade, na ordem de trabalho proposta: **Centro** (Sé) → **Oeste/Sul próximas** (Pinheiros, Vila Mariana) → **corredor Ipiranga–Heliópolis** → **Zona Sul** (Campo Limpo/Paraisópolis, M'Boi Mirim, Capela do Socorro, Parelheiros) → **Zona Leste** (Mooca, Penha, Itaquera, Guaianases, Cidade Tiradentes, São Mateus…) → **Zona Norte** (Santana, Freguesia/Brasilândia, Perus…) → **Oeste** (Butantã, Lapa).

## 5. Como contribuir

- **Rodar os scripts** e conferir números de uma subprefeitura que você conhece.
- **Caminhar e descrever** um trecho de rua, no formato do [caminhamento da Paulista](CAMINHAMENTO-PAULISTA.md): o que tem em cada esquina, marcos, comércio, clima do lugar.
- **Mapear no OpenStreetMap** (vielas, nomes de rua, alturas) — isso ajuda o Umbral e a cidade toda. Respeite as regras do OSM: nada copiado do Google.
- **Fotos próprias** de fachadas e materiais (com licença CC0 ou CC BY), para a Etapa 2.
- **Modelar marcos** no Blender com licença livre.
- Nunca envie dados baixados, assets pagos ou da Epic, nem chaves, para o repositório.

Abra uma *issue* ou um *pull request* no GitHub, em português ou inglês.
