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
| **Google Open Buildings v3** | plantas por satélite (sem altura), com confiança | CC BY 4.0 ou ODbL | **Melhor fonte de plantas nas favelas. Pode entrar.** |
| Google Open Buildings 2.5D Temporal | altura média e fração construída por ano (2016–2023), ~4 m | CC BY 4.0 ou ODbL | Pode entrar, como estimativa de altura e ocupação. |
| Microsoft Building Footprints | plantas por satélite | CDLA Permissive 2.0 | Pode entrar, mas é a mais fraca nas favelas. |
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

## 3.1 Camada unificada de edificações (por subprefeitura)

Script: [`Tools/city/camada_unificada.py`](../../Tools/city/camada_unificada.py). Gera um arquivo `.geojsonl.gz` por subprefeitura (EPSG:31983), com `fonte` e `licenca` em toda feição, mais `ATRIBUICAO.md`.

1. **Cidade formal:** todas as edificações do GeoSampa (CC BY-SA 4.0).
2. **Favelas (polígonos HABISP):** edificações do Google Open Buildings v3 com confiança ≥ 0,70, usadas sob a opção CC BY 4.0. Se o polígono do Google se sobrepõe a uma edificação do GeoSampa (≥ 30% da área ou centroide dentro), **vale o GeoSampa** e o do Google é descartado.
3. **Alturas:** `altura_original_m` guarda o valor da fonte; `altura_corrigida_m` aplica a lista de correções (erro de vírgula de Aricanduva 5143 → 5,143 m; teto de 175 m nos três casos de Pinheiros até conferir; antenas e estruturas finas continuam com a altura, marcadas como mastro em `correcao`). Nos polígonos do Google a altura é estimada pelo Open Buildings 2.5D Temporal (média da favela em 2023) ou 7,5 m. A fonte nunca é editada.
4. **Preenchimento procedural por favela** (`favelas-preenchimento-procedural.csv`): onde ainda faltam construções, o arquivo guarda quantas gerar e com quais parâmetros: 0,6 construção por domicílio, ocupação de 65% do terreno, pegada típica de 42 m², altura média da favela (padrão 7,5 m), vielas de 1 a 2 m.
5. **Licença:** o resultado é CC BY-SA 4.0 (o CC BY do Google pode entrar numa obra CC BY-SA). O OSM (ODbL) **não** entra nesta camada.

Estado: o script foi testado com dados sintéticos e o lado Google já foi gerado (193.350 edificações com confiança ≥ 0,70 dentro das favelas). A junção com os 2.817.745 prédios do GeoSampa e os números finais por subprefeitura serão publicados aqui depois da execução completa.

## 4. Cobertura por subprefeitura

Inventário completo do GeoSampa (`geoportal:edificacao`), baixado em 6 de dezembro de 2026: **2.817.745 edificações, 98 % com altura**. Cada prédio é atribuído à subprefeitura pelo centroide, usando os limites oficiais **sem simplificação** (veja "Correção de borda" abaixo). A coluna "Favelas c/ ocupação < 25 %" conta as favelas da camada HABISP em que as plantas do GeoSampa cobrem menos de 25 % do polígono.

| Subprefeitura | Edificações | Com altura | Mediana | P90 | Máx. | ≥ 50 m | Em favela | Favelas c/ ocupação < 25 % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Penha | 157.407 | 100 % | 4,0 m | 7,4 m | 128,2 m | 80 | 626 | 31 |
| Capela Do Socorro | 146.234 | 96 % | 3,5 m | 6,3 m | 83,0 m | 18 | 5.592 | 72 |
| Itaquera | 137.620 | 100 % | 4,2 m | 7,6 m | 70,4 m | 7 | 2.535 | 35 |
| Sao Mateus | 123.331 | 100 % | 4,0 m | 7,0 m | 51,0 m | 3 | 3.194 | 26 |
| Pirituba-Jaragua | 111.309 | 99 % | 4,4 m | 7,8 m | 71,3 m | 41 | 2.244 | 68 |
| Sao Miguel | 109.299 | 100 % | 3,6 m | 6,7 m | 53,2 m | 2 | 4.330 | 21 |
| Butanta | 107.364 | 95 % | 4,5 m | 7,9 m | 126,1 m | 282 | 619 | 53 |
| Mooca | 103.934 | 99 % | 5,2 m | 8,2 m | 90,2 m | 387 | 17 | 4 |
| Itaim Paulista | 102.029 | 100 % | 3,8 m | 6,7 m | 43,5 m | 0 | 2.087 | 13 |
| M Boi Mirim | 101.917 | 97 % | 3,7 m | 6,7 m | 62,1 m | 15 | 7.875 | 111 |
| Ipiranga | 98.302 | 99 % | 4,3 m | 7,6 m | 91,2 m | 210 | 1.235 | 36 |
| Aricanduva-Formosa-Carrao | 96.197 | 99 % | 4,3 m | 7,7 m | 5143,0 m | 126 | 206 | 7 |
| Campo Limpo | 95.745 | 98 % | 4,0 m | 7,2 m | 96,0 m | 298 | 2.674 | 140 |
| Santana-Tucuruvi | 93.854 | 98 % | 4,7 m | 8,2 m | 93,2 m | 373 | 105 | 10 |
| Freguesia-Brasilandia | 88.766 | 99 % | 4,6 m | 7,9 m | 78,2 m | 68 | 2.122 | 71 |
| Cidade Ademar | 87.144 | 98 % | 3,9 m | 6,9 m | 60,2 m | 6 | 4.331 | 88 |
| Vila Prudente | 83.367 | 100 % | 4,3 m | 7,9 m | 111,3 m | 73 | 139 | 17 |
| Santo Amaro | 82.749 | 96 % | 3,9 m | 7,1 m | 120,4 m | 293 | 172 | 20 |
| Jacana-Tremembe | 82.179 | 98 % | 4,3 m | 7,6 m | 71,9 m | 19 | 3.319 | 29 |
| Vila Maria-Vila Guilherme | 81.906 | 99 % | 4,4 m | 7,6 m | 72,7 m | 30 | 185 | 30 |
| Lapa | 80.552 | 98 % | 4,7 m | 8,5 m | 101,7 m | 471 | 259 | 18 |
| Casa Verde-Cachoeirinha | 75.497 | 99 % | 4,2 m | 7,6 m | 79,4 m | 49 | 513 | 30 |
| Vila Mariana | 74.958 | 97 % | 5,1 m | 8,4 m | 93,9 m | 909 | 22 | 8 |
| Pinheiros | 74.435 | 96 % | 5,8 m | 10,4 m | 319,0 m | 1.564 | 29 | 1 |
| Ermelino Matarazzo | 73.456 | 100 % | 4,0 m | 7,3 m | 101,3 m | 6 | 933 | 18 |
| Sapopemba | 71.718 | 99 % | 4,7 m | 7,8 m | 107,9 m | 1 | 2.832 | 21 |
| Guaianases | 69.992 | 100 % | 3,7 m | 7,0 m | 52,9 m | 1 | 1.850 | 23 |
| Se | 55.449 | 99 % | 6,6 m | 26,5 m | 135,5 m | 1.330 | 26 | 5 |
| Jabaquara | 47.795 | 99 % | 3,9 m | 7,2 m | 76,5 m | 63 | 566 | 46 |
| Parelheiros | 38.239 | 95 % | 3,3 m | 5,8 m | 76,2 m | 1 | 1.267 | 27 |
| Cidade Tiradentes | 33.729 | 100 % | 3,6 m | 6,8 m | 36,4 m | 0 | 602 | 7 |
| Perus | 30.493 | 97 % | 3,9 m | 7,3 m | 47,9 m | 0 | 83 | 26 |
| Fora Do Municipio | 779 | 97 % | 3,5 m | 6,4 m | 11,8 m | 0 | 96 | 0 |
| **Total** | **2.817.745** | **98 %** | | | | **6.726** | **52.685** | **1112** |

Dados: PMSP / GeoSampa, CC BY-SA 4.0. Gerado por [`Tools/city/geosampa_inventario.py`](../../Tools/city/README.md) e [`geosampa_reatribuir.py`](../../Tools/city/README.md).

### Correção de borda

A primeira versão usou limites simplificados e deixou **3.229 prédios "fora"** de qualquer subprefeitura. Com os limites completos (`geosampa_reatribuir.py`, shapely): **2.450 foram para a subprefeitura certa** (sobretudo Parelheiros 592, M'Boi Mirim 529, Cidade Ademar 297, Butantã 284, Itaim Paulista 131), **779 ficam fora do limite do município** (provavelmente divisa e represas; a conferir) e **368 prédios que já estavam atribuídos mudaram de subprefeitura** por causa da divisa mais precisa (por exemplo, 260 de Santana-Tucuruvi para Casa Verde-Cachoeirinha). Prédios fora de qualquer limite, mas a até 100 m de um, são ligados ao limite mais próximo e marcados com `limite: "proximo"`.

### Alturas suspeitas: sinalizadas, não editadas

Os dados originais não foram alterados. As sinalizações estão em `correcoes-alturas-geosampa.csv` (só dados do GeoSampa, CC BY-SA) e a evidência do OSM em `conferencia-alturas-osm.csv` (ODbL, arquivo separado). Regras do `Tools/city/alturas_conferir.py`:

| Sinal | Quantos | O que fazer |
|---|---:|---|
| Altura > 300 m | 2 | **5.143 m** (Aricanduva, id 2619170, lat -23,5617 lon -46,5418): é erro de vírgula. O OSM tem 5,143 m no mesmo prédio. Corrigir para ~5,1 m. **319 m** (Pinheiros, id 458010, lat -23,6121 lon -46,6932): impossível, nenhum prédio de SP passa de 175 m. |
| Altura entre 180 e 300 m | 2 | Pinheiros, ids 457737 (297 m) e 458009 (248 m), perto do primeiro: provável guindaste, mastro ou erro do LiDAR. Limitar a 175 m até conferir. |
| ≥ 100 m com área < 100 m² | 11 | Em geral estruturas no topo de torres do Centro (antenas, caixas). Tratar como mastro. |
| ≥ 60 m com área < 30 m² | 81 | Idem. |
| Altura negativa | 0 | — |

**Conferência com as torres mais altas de São Paulo.** O GeoSampa (levantamento de 2017, atualizado em 2020) **mede menos que a realidade nos prédios mais altos** e **não tem os prédios construídos depois de 2017**:

| Prédio | Altura conhecida / OSM | GeoSampa (maior altura num raio de 60 m) |
|---|---:|---:|
| Mirante do Vale | 170 m | 131 m |
| Edifício Altino Arantes (Banespa) | 161 m | 130 m |
| Centro Empresarial Nações Unidas, Torre Norte | 158 m | 136 m |
| Edifício Platina 220 (Tatuapé, entregue em 2018) | 172 m | **6,8 m** (obra / terreno) |
| Figueira Altos do Tatuapé | 168 m (OSM) | 47 m |
| Faria Lima B32 Office Tower | 123 m (OSM) | 7 m |
| Edifício Copan, Birmann 21, TRT-2, Tribunal de Justiça | 110–118 m | iguais ao OSM (que provavelmente importou essas alturas do GeoSampa) |

Conclusões: (1) para as ~30 torres mais altas, usar uma lista de correção manual (OSM / CTBUH / projeto) por cima do GeoSampa; (2) os prédios novos (2018 em diante) vão faltar ou estar baixos, o que pede uma segunda fonte (OSM atual, Open Buildings, fotos); (3) as alturas do OSM em prédios altos são, em grande parte, **iguais às do GeoSampa** (provável importação), então não são uma conferência independente (razão OSM/GeoSampa mediana = 1,0 em 15.388 pares ≥ 30 m).

### Lacuna principal: as favelas

O GeoSampa mapeia muito bem a cidade formal, mas **quase não tem as casas dentro das favelas**. A camada HABISP registra **397.408 domicílios** em 1.697 favelas. Quantas construções cada fonte enxerga dentro dos polígonos:

| Favela | Domicílios (HABISP) | Área (ha) | GeoSampa | OSM | Microsoft | Google OB v3 | Google 2.5D Temporal 2023 (estimativa) |
|---|---:|---:|---:|---:|---:|---:|---:|
| PARAISÓPOLIS | 17.159 | 74,8 | 110 | 3.414 | 1.065 | 6.683 | 7.859 |
| HELIÓPOLIS | 15.843 | 62,6 | 571 | 3 | 433 | 6.601 | 7.002 |
| SINHÁ | 3.500 | 16,5 | 863 | 892 | 32 | 1.832 | 1.924 |
| JARDIM JAQUELINE | 3.392 | 13,4 | 9 | 0 | 158 | 1.468 | 1.638 |
| JARDIM COLOMBO | 3.244 | 14,5 | 23 | 190 | 280 | 1.223 | 1.510 |
| JARDIM NORONHA I, II E III | 3.237 | 13,0 | 410 | 382 | 149 | 1.261 | 1.332 |
| PARQUE NOVO GRAJAÚ / JOÃO CABANAS | 2.500 | 30,7 | 24 | 10 | 136 | 529 | 570 |
| CAIXA D'AGUA | 2.500 | 8,1 | 164 | 157 | 72 | 1.159 | 1.130 |
| SAPÉ | 2.429 | 8,3 | 13 | 0 | 72 | 620 | 700 |
| JARDIM FIM DE SEMANA | 2.318 | 12,4 | 14 | 6 | 180 | 1.584 | 1.741 |
| PARANAPANEMA IV | 2.000 | 8,4 | 498 | 526 | 139 | 790 | 879 |
| SÃO REMO | 2.000 | 8,3 | 6 | 1 | 100 | 1.021 | 1.106 |
| **Todas as 1.697 favelas** | **397.408** | | **52.685** | **49.264** | **31.573** | **249.894** | **271.470** |

| Fonte | Total nas favelas | Por domicílio | Mediana por domicílio (favelas com ≥ 50 dom.) | Favelas com menos de 10 % | Favelas com zero |
|---|---:|---:|---:|---:|---:|
| GeoSampa (CC BY-SA 4.0) | 52.685 | 0,13 | 0,05 | 700 de 1114 | 239 |
| OpenStreetMap (ODbL) | 49.264 | 0,12 | 0,00 | 781 de 1114 | 844 |
| Microsoft Building Footprints (CDLA Permissive 2.0) | 31.573 | 0,08 | 0,06 | 753 de 1114 | 293 |
| **Google Open Buildings v3** (CC BY 4.0 ou ODbL) | **249.894** (193.542 com confiança ≥ 0,70) | **0,63** | **0,61** | **13 de 1114** | 25 |
| **Google Open Buildings 2.5D Temporal** (Sentinel-2, 2023; CC BY 4.0 ou ODbL) | 271.470 (2016: 234.578) | 0,68 | 0,66 | 15 de 1114 | 4 |

Leitura:

- **Google Open Buildings v3 é a melhor fonte de plantas** nas favelas: cobre quase todas (só 25 favelas ficam com zero) e tem ~0,6 construção por domicílio, o que bate com prédios de 2 a 3 andares com mais de uma família. Em **Heliópolis**: 6.601 construções (GeoSampa 571, Microsoft 433, OSM 3). Em **Paraisópolis**: 6.683 (GeoSampa 110, OSM 3.414, Microsoft 1.065). Cada polígono do Google traz área e confiança; a confiança ≥ 0,70 é o corte recomendado para uso direto.
- **O 2.5D Temporal** não dá plantas (resolução efetiva de ~4 m), mas dá **altura média e fração construída** por favela e por ano, e permite ver crescimento: +16 % de construções em todas as favelas entre 2016 e 2023 (234.578 → 271.470; Heliópolis 6.497 → 7.002, Paraisópolis 6.899 → 7.859), e ocupações novas como o Parque Novo Grajaú (23 → 570).
- **Parâmetros para gerar o casario** (mediana das 593 favelas com mais de 1 ha): ocupação do terreno **65 %** (percentis 10 e 90: 38 % e 77 %; Heliópolis 70 %, Paraisópolis 68 %), altura média **7,5 m** (6,2–9,6 m; Heliópolis 8,8 m, ou seja, ~3 andares), área típica de uma construção **42 m²** (17–99 m²).
- **OSM** é muito desigual: em Paraisópolis tem 3.414, mas em Heliópolis só 3 e em **844 favelas zero**. Em vários distritos o OSM quase não tem prédios (Freguesia-Brasilândia 1.449, Cidade Ademar 502, Jabaquara 664, Casa Verde 1.347 contra 75 a 90 mil no GeoSampa), porque a importação da Prefeitura de 2015 não cobriu tudo. Serve para ruas, vielas e nomes, não para prédios.
- **Microsoft** é a mais fraca (0,08 por domicílio; provavelmente junta telhados colados em blocos grandes): usar só para conferir.

Comparação na cidade inteira (centroides por subprefeitura; o Google conta mais que o GeoSampa porque separa construções de um mesmo lote e inclui favelas):

| Subprefeitura | GeoSampa | OSM | Google OB v3 | Google OB v3 (conf. ≥ 0,70) |
|---|---:|---:|---:|---:|
| Penha | 157.407 | 156.243 | 186.983 | 157.143 |
| Capela Do Socorro | 146.234 | 143.831 | 254.379 | 201.517 |
| Itaquera | 137.620 | 137.523 | 181.580 | 150.308 |
| Sao Mateus | 123.331 | 121.849 | 175.876 | 142.858 |
| Pirituba-Jaragua | 111.309 | 36.249 | 151.929 | 120.730 |
| Sao Miguel | 109.299 | 108.430 | 130.552 | 111.639 |
| Butanta | 107.364 | 25.169 | 141.282 | 113.504 |
| Mooca | 103.934 | 101.571 | 128.436 | 105.212 |
| Itaim Paulista | 102.029 | 101.820 | 132.241 | 111.463 |
| M Boi Mirim | 101.917 | 102.725 | 189.980 | 148.993 |
| Ipiranga | 98.302 | 27.649 | 149.570 | 123.657 |
| Aricanduva-Formosa-Carrao | 96.197 | 95.658 | 114.321 | 94.179 |
| Campo Limpo | 95.745 | 92.301 | 163.897 | 128.148 |
| Santana-Tucuruvi | 93.854 | 91.995 | 116.914 | 96.453 |
| Freguesia-Brasilandia | 88.766 | 1.449 | 132.560 | 103.205 |
| Cidade Ademar | 87.144 | 502 | 146.412 | 116.513 |
| Vila Prudente | 83.367 | 82.628 | 101.800 | 84.582 |
| Santo Amaro | 82.749 | 4.065 | 95.611 | 76.568 |
| Jacana-Tremembe | 82.179 | 80.925 | 117.875 | 97.695 |
| Vila Maria-Vila Guilherme | 81.906 | 81.148 | 120.434 | 99.771 |
| Lapa | 80.552 | 56.630 | 95.134 | 76.205 |
| Casa Verde-Cachoeirinha | 75.497 | 1.347 | 112.056 | 89.184 |
| Vila Mariana | 74.958 | 69.816 | 83.139 | 67.688 |
| Pinheiros | 74.435 | 46.926 | 72.178 | 57.933 |
| Ermelino Matarazzo | 73.456 | 73.175 | 84.434 | 71.600 |
| Sapopemba | 71.718 | 71.857 | 88.743 | 72.954 |
| Guaianases | 69.992 | 69.557 | 102.496 | 85.027 |
| Se | 55.449 | 53.290 | 65.084 | 52.677 |
| Jabaquara | 47.795 | 664 | 75.294 | 59.999 |
| Parelheiros | 38.239 | 38.192 | 98.426 | 80.369 |
| Cidade Tiradentes | 33.729 | 32.199 | 55.027 | 44.295 |
| Perus | 30.493 | 30.000 | 57.487 | 46.773 |
| **Total** | **2.816.966** | **2.137.383** | **3.922.130** | **3.188.842** |

### Abordagem recomendada para as favelas

1. **Prédios formais e ruas consolidadas:** GeoSampa (planta + altura), corrigido pela lista de sinais acima.
2. **Dentro de cada polígono HABISP:** Google Open Buildings v3 com confiança ≥ 0,70 como planta base, e GeoSampa onde já existir (o GeoSampa tem prioridade, e as plantas do Google que o cobrem são descartadas). Camadas ficam em arquivos separados, cada uma com a sua atribuição.
3. **Altura:** altura do 2.5D Temporal (média da favela) ou 7,5 m (≈ 3 andares) por padrão, com variação aleatória de ±1 andar; GeoSampa quando tiver.
4. **Completar por regra (PCG)** onde as plantas ainda são poucas (favelas com menos de 0,2 construção por domicílio, ou com ocupação < 25 %): preencher o polígono até a **ocupação mediana de 65 %**, com construções de 17 a 99 m² (mediana 42 m²), em fileiras coladas e **vielas de 1 a 2 m** entre elas, e número de construções ≈ **0,6 × domicílios** (domicílios HABISP).
5. **Vielas e nomes:** ruas do OSM; o resto das vielas sai do espaço entre as plantas do Google e do 2.5D (onde a fração construída cai) e de **mapeamento coletivo** com moradores.
6. **Reconferir a cada atualização** (o Google 2.5D tem anual até 2023) e deixar claro nos créditos quais plantas são de satélite e quais são geradas por regra.

Todos os números por favela estão em `cobertura-favelas.csv` (1.697 favelas, fora do Git). Os scripts que geram a comparação estão em [`Tools/city`](../../Tools/city/README.md).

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
- **Mapear no OpenStreetMap** (vielas, nomes de rua, alturas) — isso ajuda o 1 Umbral e a cidade toda. Respeite as regras do OSM: nada copiado do Google.
- **Fotos próprias** de fachadas e materiais (com licença CC0 ou CC BY), para a Etapa 2.
- **Modelar marcos** no Blender com licença livre.
- Nunca envie dados baixados, assets pagos ou da Epic, nem chaves, para o repositório.

Abra uma *issue* ou um *pull request* no GitHub, em português ou inglês.
