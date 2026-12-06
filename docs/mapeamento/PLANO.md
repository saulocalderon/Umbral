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

Inventário completo do GeoSampa (`geoportal:edificacao`), baixado em 6 de dezembro de 2026: **2.817.745 edificações, 98 % com altura**. Cada prédio foi atribuído à subprefeitura pelo centroide. "Fora" são 3.229 prédios na borda, que caíram fora dos limites simplificados. A coluna "Favelas c/ ocupação < 25 %" conta as favelas da camada HABISP em que as plantas cobrem menos de 25 % do polígono, o que indica lacuna.

| Subprefeitura | Edificações | Com altura | Mediana | P90 | Máx. | ≥ 50 m | Em favela | Favelas c/ ocupação < 25 % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Penha | 157.405 | 100 % | 4,0 m | 7,4 m | 128,2 m | 80 | 627 | 24 |
| Capela Do Socorro | 146.232 | 96 % | 3,5 m | 6,3 m | 83,0 m | 18 | 5.592 | 58 |
| Itaquera | 137.614 | 100 % | 4,2 m | 7,6 m | 70,4 m | 7 | 2.532 | 26 |
| Sao Mateus | 123.257 | 100 % | 4,0 m | 7,0 m | 51,0 m | 3 | 3.192 | 21 |
| Pirituba-Jaragua | 111.297 | 99 % | 4,4 m | 7,8 m | 71,3 m | 41 | 2.245 | 55 |
| Sao Miguel | 109.205 | 100 % | 3,6 m | 6,7 m | 53,2 m | 2 | 4.273 | 17 |
| Butanta | 107.080 | 95 % | 4,5 m | 7,9 m | 126,1 m | 282 | 619 | 35 |
| Mooca | 103.932 | 99 % | 5,2 m | 8,2 m | 90,2 m | 387 | 18 | 1 |
| Itaim Paulista | 101.899 | 100 % | 3,8 m | 6,7 m | 43,5 m | 0 | 2.088 | 11 |
| M Boi Mirim | 101.392 | 97 % | 3,7 m | 6,7 m | 62,1 m | 15 | 7.837 | 92 |
| Ipiranga | 98.280 | 99 % | 4,3 m | 7,6 m | 91,2 m | 210 | 1.235 | 33 |
| Aricanduva-Formosa-Carrao | 96.190 | 99 % | 4,3 m | 7,7 m | 5143,0 m | 126 | 206 | 5 |
| Campo Limpo | 95.656 | 98 % | 4,0 m | 7,2 m | 96,0 m | 298 | 2.665 | 121 |
| Santana-Tucuruvi | 94.101 | 98 % | 4,7 m | 8,2 m | 93,2 m | 373 | 108 | 7 |
| Freguesia-Brasilandia | 88.767 | 99 % | 4,6 m | 7,9 m | 78,2 m | 68 | 2.120 | 61 |
| Cidade Ademar | 86.848 | 98 % | 3,9 m | 6,9 m | 60,2 m | 6 | 4.302 | 73 |
| Vila Prudente | 83.330 | 100 % | 4,3 m | 7,9 m | 111,3 m | 73 | 139 | 11 |
| Santo Amaro | 82.745 | 96 % | 3,9 m | 7,1 m | 120,4 m | 293 | 171 | 15 |
| Jacana-Tremembe | 82.160 | 98 % | 4,3 m | 7,6 m | 71,9 m | 19 | 3.319 | 20 |
| Vila Maria-Vila Guilherme | 81.897 | 99 % | 4,4 m | 7,6 m | 72,7 m | 30 | 184 | 18 |
| Lapa | 80.524 | 98 % | 4,7 m | 8,5 m | 101,7 m | 471 | 258 | 10 |
| Casa Verde-Cachoeirinha | 75.236 | 99 % | 4,2 m | 7,6 m | 79,4 m | 49 | 510 | 25 |
| Vila Mariana | 74.958 | 97 % | 5,1 m | 8,4 m | 93,9 m | 909 | 22 | 2 |
| Pinheiros | 74.435 | 96 % | 5,8 m | 10,4 m | 319,0 m | 1.564 | 29 | 1 |
| Ermelino Matarazzo | 73.446 | 100 % | 4,0 m | 7,3 m | 101,3 m | 6 | 933 | 12 |
| Sapopemba | 71.694 | 99 % | 4,7 m | 7,8 m | 107,9 m | 1 | 2.831 | 18 |
| Guaianases | 69.927 | 100 % | 3,8 m | 7,0 m | 52,9 m | 1 | 1.849 | 21 |
| Se | 55.447 | 99 % | 6,6 m | 26,5 m | 135,5 m | 1.330 | 26 | 2 |
| Jabaquara | 47.774 | 99 % | 3,9 m | 7,2 m | 76,5 m | 63 | 564 | 40 |
| Parelheiros | 37.649 | 96 % | 3,3 m | 5,8 m | 76,2 m | 1 | 1.267 | 13 |
| Cidade Tiradentes | 33.691 | 100 % | 3,6 m | 6,8 m | 36,4 m | 0 | 603 | 7 |
| Perus | 30.448 | 97 % | 3,9 m | 7,3 m | 47,9 m | 0 | 83 | 12 |
| Fora | 3.229 | 94 % | 3,4 m | 6,3 m | 21,8 m | 0 | 241 | 6 |
| **Total** | **2.817.745** | **98 %** | | | | **6.726** | **52.688** | **1112** |

Dados: PMSP / GeoSampa, CC BY-SA 4.0. Gerado por [`Tools/city/geosampa_inventario.py`](../../Tools/city/README.md).

**Alturas com erro:** há valores impossíveis, como 5.143 m em Aricanduva e 319 m em Pinheiros (o prédio mais alto da cidade tem menos de 200 m). No jogo, alturas acima de 180 m precisam de conferência manual.

### Lacuna principal: as favelas

O GeoSampa mapeia muito bem a cidade formal, mas **quase não tem as casas dentro das favelas**:

- a camada HABISP registra **397.408 domicílios** em 1.697 favelas, e o GeoSampa só tem **52.688 edificações** dentro delas, cerca de 13 %;
- na mediana, há 0,05 edificação mapeada por domicílio, e 700 das 1.114 favelas com 50 domicílios ou mais têm menos de 10 % de cobertura;
- em **Heliópolis**, são 15.843 domicílios para 571 edificações no GeoSampa (433 no Microsoft Building Footprints);
- em **Paraisópolis**, são 17.159 domicílios para 110 edificações no GeoSampa (1.065 no Microsoft).

As plantas do Microsoft (satélite, CDLA Permissive 2.0) também falham: somam 31.573 dentro das favelas, porque juntam telhados colados em blocos grandes. Para mapear as vielas de verdade, os próximos passos são:

1. testar o **Google Open Buildings v3**, que costuma separar melhor casas coladas;
2. ver o que o **OpenStreetMap** já tem em cada favela;
3. organizar **mapeamento coletivo** com moradores e com projetos que já fazem isso nas comunidades;
4. enquanto isso, gerar o casario por regra (PCG), usando a área, os domicílios e as vielas conhecidas.

Maiores lacunas (favelas com mais de 2 ha e ocupação abaixo de 25 %):

| Favela | Subprefeitura | Área (ha) | Edificações | Ocupação |
|---|---|---:|---:|---:|
| PARAISÓPOLIS | Campo Limpo | 74,8 | 110 | 2 % |
| HELIÓPOLIS | Ipiranga | 62,6 | 571 | 6 % |
| BOULEVARD DA PAZ | M Boi Mirim | 37,7 | 705 | 14 % |
| PARQUE NOVO GRAJAÚ / JOÃO CABANAS | Capela Do Socorro | 30,7 | 24 | 0 % |
| CHÁCARA SANTA MARIA | Campo Limpo | 22,7 | 731 | 22 % |
| JARDIM NOVA PANTANAL | Cidade Ademar | 22,0 | 530 | 15 % |
| PARAGUAI | Capela Do Socorro | 17,2 | 123 | 5 % |
| PARQUE TAIPAS | Pirituba-Jaragua | 17,0 | 254 | 8 % |
| CHÁCARA SONHO AZUL - A | Fora | 15,7 | 691 | 24 % |
| GUAICURI I | Cidade Ademar | 14,9 | 185 | 6 % |
| JARDIM COLOMBO | Butanta | 14,5 | 23 | 2 % |
| NOVA GRAJAU I E II | Capela Do Socorro | 14,4 | 191 | 9 % |
| JARDIM PARANÁ | Freguesia-Brasilandia | 13,9 | 42 | 2 % |
| JARDIM JAQUELINE | Butanta | 13,4 | 9 | 0 % |
| BENTO GUELFI | Sao Mateus | 13,4 | 4 | 0 % |

### Corredor Paulista → Heliópolis (OpenStreetMap)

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
