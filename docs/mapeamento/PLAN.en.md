🇧🇷 [Português](PLANO.md) | 🇺🇸 English · [Roadmap](../../ROADMAP.en.md) · [Sources and attribution (pt)](FONTES-E-ATRIBUICAO.md)

# São Paulo city mapping plan

**Stage 1 of the [roadmap](../../ROADMAP.en.md): map the whole city as it really is.** Every building, house, street, alley (*viela*) and landmark in all 32 subprefeituras (boroughs), from the centre to the outskirts and favelas. Appearance patterns (Stage 2) and weighted birth (Stage 3) come only after that.

## 1. Data sources

| Source | Content | Licence | Verdict |
|---|---|---|---|
| **GeoSampa** (São Paulo City Hall) — WFS `geoportal:edificacao` | 2,817,745 buildings, footprint + measured height (`qt_altura_edificacao`), SIRGAS 2000 / UTM 23S (EPSG:31983) | CC BY-SA 4.0 | **Main building source. Can ship in the game.** |
| GeoSampa — other layers | subprefeitura, distrito_municipal, favelas/núcleos/loteamentos/cortiços (HABISP), lots, sidewalks, trees, 2020 DTM/DSM | CC BY-SA 4.0 (check per layer) | Can ship. |
| **OpenStreetMap** | streets, alleys, names, landmarks, POIs | ODbL 1.0 | **Main source for streets and names. Can ship.** |
| **Google Open Buildings v3** | satellite footprints (no height), with confidence | CC BY 4.0 or ODbL | **Best footprint source in favelas. Can ship.** |
| Google Open Buildings 2.5D Temporal | yearly mean height and built fraction (2016–2023), ~4 m | CC BY 4.0 or ODbL | Can ship, as a height and coverage estimate. |
| Microsoft Building Footprints | satellite footprints | CDLA Permissive 2.0 | Can ship, but weakest in favelas. |
| M3DC LiDAR (AWS `pmsp-lidar`, 2017) | city-wide point cloud | GPL-3.0 | **Reference only** (conflicts with MIT and the Unreal EULA). |
| ArcGIS "São Paulo Buildings 3D" | repackaged GeoSampa buildings | no licence | Reference only. |
| Cesium ion / Google 3D Tiles | 3D streaming | own terms | Editor preview only; nothing copied. |

GeoSampa (CC BY-SA) and OSM (ODbL) are different share-alike licences and **must not be merged into one database**. Keep derived layers in separate files, each with its own credit: "PMSP / GeoSampa — CC BY-SA 4.0" and "© OpenStreetMap contributors — ODbL".

The City Hall 3D survey dates from 2017 (with a new flight and laser profiling in 2020). Newer buildings may be missing, and favelas change fast. The map represents the physical city.

## 2. What ships and what is reference only

- **Ships:** GeoSampa footprints and heights, OSM streets and names, Open Buildings/Microsoft footprints for gaps, GeoSampa DTM or Copernicus terrain, CC0 textures.
- **Reference only (look, never copy):** GPL LiDAR, Google 3D Tiles, Cesium World Terrain/OSM Buildings, the ArcGIS layer, Street View photos, Sketchfab/CGTrader models without a free licence.
- **Never in the public repo:** downloaded data, Epic/Fab/MetaHuman assets, tokens and keys.

## 3. Pipeline

1. **Download** with the scripts in [`Tools/city`](../../Tools/city/README.md):
   - `geosampa_inventario.py` fetches all 2.8M buildings through the WFS in resumable pages of 20k, plus subprefeituras, districts and favelas;
   - `osm_baixar.py` (or a Geofabrik `.pbf` extract for the whole city) fetches streets and names.
2. **Organise:** each building is tagged with its subprefeitura, district and favela (centroid point-in-polygon) and written to one file per subprefeitura (`.geojsonl.gz`), outside Git.
3. **Measure:** stats per subprefeitura (count, how many have height, median and max height, buildings ≥ 30/50/100 m) and per favela (buildings per hectare, built-up ratio) to find gaps.
4. **Fill gaps:** compare favelas with Open Buildings/Microsoft/OSM; collective field mapping where no open data shows the alleys.
5. **Generate in Unreal:** convert to a local frame (origin near Praça Oswaldo Cruz), extrude footprints with PCG in World Partition cells, with Nanite and HLOD; DTM terrain; hand-modelled landmarks.
6. **Patterns (Stage 2):** derive façade types, materials and density per area from the stats.

## 3.1 Unified building layer (per subprefeitura)

Script: [`Tools/city/camada_unificada.py`](../../Tools/city/camada_unificada.py). It writes one `.geojsonl.gz` per subprefeitura (EPSG:31983), with `fonte` (source) and `licenca` (license) on every feature, plus `ATRIBUICAO.md`.

1. **Formal city:** every GeoSampa building (CC BY-SA 4.0).
2. **Favelas (HABISP polygons):** Google Open Buildings v3 footprints with confidence ≥ 0.70, used under the CC BY 4.0 option. If a Google polygon overlaps a GeoSampa building (≥ 30% of its area, or centroid inside), **GeoSampa wins** and the Google one is dropped.
3. **Heights:** `altura_original_m` keeps the source value; `altura_corrigida_m` applies the corrections list (Aricanduva comma error 5143 → 5.143 m; 175 m cap on the three Pinheiros cases until checked; antennas and thin structures keep their height, tagged as masts in `correcao`). Google polygons get a height from Open Buildings 2.5D Temporal (favela mean, 2023) or 7.5 m. The source is never edited.
4. **Procedural fill per favela** (`favelas-preenchimento-procedural.csv`): where buildings are still missing, the file stores how many to generate and the parameters: 0.6 buildings per household, 65% site coverage, 42 m² typical footprint, favela mean height (default 7.5 m), 1–2 m alleys.
5. **License:** the result is CC BY-SA 4.0 (CC BY Google data can be included in a CC BY-SA work). OSM (ODbL) is **not** part of this layer.

**Result (7 December 2026, run on the ONEXPLAYER):** the unified layer has **2,968,552 buildings**, in 33 files (one per subprefeitura, plus "outside the municipality"; 221 MB compressed, outside Git):

- **2,817,745** from GeoSampa (whole city, downloaded again from the WFS on the ONEXPLAYER: 400 MB);
- **150,807** from Google Open Buildings v3 added inside favelas. Of the 193,350 Google buildings with confidence ≥ 0.70 inside favelas, **42,543 were dropped** because they overlapped a GeoSampa building; another 56,285 were left out for confidence below 0.70.

Inside the favela polygons the layer has **205,868 buildings**: 55,061 from GeoSampa and 150,807 from Google. **788 of the 1,713 polygons** still need procedural fill, about **38,841 buildings** (the Google-only side had 994 polygons and 44,112).

| Subprefeitura | GeoSampa | Google added (favelas) | **Total in unified layer** |
|---|---:|---:|---:|
| Penha | 157.489 | 3.649 | **161.138** |
| Capela Do Socorro | 146.234 | 9.973 | **156.207** |
| Itaquera | 137.597 | 4.419 | **142.016** |
| Sao Mateus | 123.337 | 5.750 | **129.087** |
| M Boi Mirim | 101.939 | 17.081 | **119.020** |
| Pirituba-Jaragua | 111.358 | 6.793 | **118.151** |
| Campo Limpo | 95.752 | 21.688 | **117.440** |
| Butanta | 107.356 | 7.687 | **115.043** |
| Sao Miguel | 109.205 | 3.529 | **112.734** |
| Ipiranga | 98.307 | 7.928 | **106.235** |
| Itaim Paulista | 102.124 | 3.097 | **105.221** |
| Mooca | 103.927 | 359 | **104.286** |
| Cidade Ademar | 87.136 | 15.240 | **102.376** |
| Freguesia-Brasilandia | 88.774 | 8.562 | **97.336** |
| Aricanduva-Formosa-Carrao | 96.205 | 341 | **96.546** |
| Santana-Tucuruvi | 93.845 | 326 | **94.171** |
| Vila Maria-Vila Guilherme | 81.893 | 3.092 | **84.985** |
| Vila Prudente | 83.348 | 1.374 | **84.722** |
| Jacana-Tremembe | 82.186 | 2.249 | **84.435** |
| Santo Amaro | 82.723 | 1.200 | **83.923** |
| Lapa | 80.474 | 626 | **81.100** |
| Casa Verde-Cachoeirinha | 75.498 | 4.104 | **79.602** |
| Sapopemba | 71.745 | 6.134 | **77.879** |
| Ermelino Matarazzo | 73.426 | 1.842 | **75.268** |
| Vila Mariana | 74.953 | 261 | **75.214** |
| Pinheiros | 74.497 | 10 | **74.507** |
| Guaianases | 69.997 | 2.010 | **72.007** |
| Se | 55.444 | 197 | **55.641** |
| Jabaquara | 47.826 | 3.743 | **51.569** |
| Parelheiros | 38.241 | 2.938 | **41.179** |
| Cidade Tiradentes | 33.725 | 2.105 | **35.830** |
| Perus | 30.470 | 2.033 | **32.503** |
| Fora Do Municipio | 714 | 467 | **1.181** |
| **Total** | **2.817.745** | **150.807** | **2.968.552** |

**Before and after in the favelas.** "Google ≥ 0.70 alone" is the Google layer inside favelas before removing what overlaps GeoSampa (the earlier comparison baseline). "Coverage" is the footprint area divided by the favela polygon area.

| Favela | Households | GeoSampa only | Google ≥ 0.70 alone (before) | Google added | **After the merge** | Coverage GeoSampa only | Coverage Google alone | **Coverage after** | To generate (procedural) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| PARAISÓPOLIS | 17.159 | 104 | 4.944 | 4.872 | **4.976** | 1,9 % | 43,8 % | **44,1 %** | 3.716 |
| HELIÓPOLIS | 15.843 | 594 | 5.523 | 5.032 | **5.626** | 6,6 % | 55,6 % | **57,1 %** | 1.179 |
| SINHÁ | 3.500 | 874 | 1.487 | 833 | **1.707** | 33,0 % | 47,6 % | **56,3 %** | 343 |
| JARDIM JAQUELINE | 3.392 | 1 | 1.124 | 1.123 | **1.124** | 0,0 % | 48,7 % | **48,7 %** | 522 |
| JARDIM COLOMBO | 3.244 | 25 | 886 | 862 | **887** | 2,2 % | 39,9 % | **40,8 %** | 835 |
| JARDIM NORONHA I, II E III | 3.237 | 425 | 963 | 679 | **1.104** | 18,8 % | 42,2 % | **46,5 %** | 575 |
| PARQUE NOVO GRAJAÚ / JOÃO CABANAS | 2.500 | 14 | 427 | 419 | **433** | 0,4 % | 8,2 % | **8,5 %** | 1.067 |
| CAIXA D'AGUA | 2.500 | 159 | 947 | 841 | **1.000** | 10,7 % | 54,0 % | **56,8 %** | 159 |
| SAPÉ | 2.429 | 9 | 473 | 471 | **480** | 0,6 % | 36,5 % | **37,0 %** | 555 |
| JARDIM FIM DE SEMANA | 2.318 | 6 | 1.203 | 1.194 | **1.200** | 0,7 % | 45,0 % | **45,2 %** | 191 |
| PARANAPANEMA IV | 2.000 | 529 | 601 | 200 | **729** | 47,9 % | 47,5 % | **62,1 %** | 59 |
| SÃO REMO | 2.000 | 7 | 713 | 707 | **714** | 1,0 % | 45,4 % | **45,8 %** | 378 |
| **All favelas (1,697 names, 1,713 polygons)** | **397.408** | **55.061** | **193.350** | **150.807** | **205.868** | **14,3 %** | **44,2 %** | **47,3 %** | **38.841** |

Reading: the merge raises the average favela coverage from **14.3 %** (GeoSampa only) to **47.3 %**. In **Heliópolis** it goes from 6.6 % (GeoSampa only) and 55.6 % (Google alone) to **57.1 %**; in **Paraisópolis**, from 1.9 % and 43.8 % to **44.1 %**. The gain over Google alone is small in these two because GeoSampa barely maps them; it is larger where GeoSampa already had houses (Sinhá 47.6 % → 56.3 %, Paranapanema IV 47.5 % → 62.1 %). The coverage target for procedural fill is 65 %, so many favelas still lack buildings.

**Centroid fix (7 December 2026).** The `cx`/`cy` centroids stored by the inventory were computed with absolute UTM coordinates (y ≈ 7.4 million) and lost precision: `cy` was off by tens of metres. This shifted the assignment of buildings near subprefeitura and favela borders. `geosampa_inventario.py` and `geosampa_reatribuir.py` now compute the centroid with a local origin, and the reassignment and the unified layer were redone. As a result, GeoSampa buildings inside favelas went from 52,685 to **54,995** (by the `favela` field; the per-polygon sum is 55,061 because some favela polygons overlap). An earlier run of the unified layer, with the old centroid, gave 46,825 GeoSampa buildings in favelas and 201,190 in total inside them; the numbers above are from the corrected run.

**Height 0.** GeoSampa stores 0 where there is no height (about 2 % of buildings). `camada_unificada.py` now marks these as `sem_altura` instead of copying 0 into `altura_corrigida_m`. The layer generated on 7 December was built before this change.

## 4. Coverage by subprefeitura

Full GeoSampa inventory (`geoportal:edificacao`), downloaded on 6 December 2026: **2,817,745 buildings, 98 % with height**. Each building is assigned to a subprefeitura by its centroid against the official boundaries **without simplification**. Number format in the tables is Brazilian (`1.000` = one thousand, `4,0` = 4.0).

| Subprefeitura | Buildings | With height | Median | P90 | Max | ≥ 50 m | In favelas | Favelas with < 25 % built |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Penha | 157.489 | 100 % | 4,0 m | 7,4 m | 128,2 m | 80 | 608 | 29 |
| Capela Do Socorro | 146.234 | 96 % | 3,5 m | 6,3 m | 83,0 m | 18 | 5.822 | 68 |
| Itaquera | 137.597 | 100 % | 4,2 m | 7,6 m | 70,4 m | 7 | 2.902 | 33 |
| Sao Mateus | 123.337 | 100 % | 4,0 m | 7,0 m | 51,0 m | 3 | 3.407 | 27 |
| Pirituba-Jaragua | 111.358 | 99 % | 4,4 m | 7,8 m | 71,3 m | 41 | 2.335 | 68 |
| Sao Miguel | 109.205 | 100 % | 3,6 m | 6,7 m | 53,2 m | 2 | 4.606 | 20 |
| Butanta | 107.356 | 95 % | 4,5 m | 7,9 m | 126,1 m | 283 | 618 | 51 |
| Mooca | 103.927 | 99 % | 5,2 m | 8,2 m | 90,2 m | 387 | 19 | 4 |
| Itaim Paulista | 102.124 | 100 % | 3,8 m | 6,7 m | 43,5 m | 0 | 2.277 | 12 |
| M Boi Mirim | 101.939 | 97 % | 3,7 m | 6,7 m | 62,1 m | 15 | 7.965 | 110 |
| Ipiranga | 98.307 | 99 % | 4,3 m | 7,6 m | 91,2 m | 210 | 1.255 | 34 |
| Aricanduva-Formosa-Carrao | 96.205 | 99 % | 4,3 m | 7,7 m | 5143,0 m | 126 | 197 | 7 |
| Campo Limpo | 95.752 | 98 % | 4,0 m | 7,2 m | 96,0 m | 297 | 2.670 | 137 |
| Santana-Tucuruvi | 93.845 | 98 % | 4,7 m | 8,2 m | 93,2 m | 373 | 99 | 9 |
| Freguesia-Brasilandia | 88.774 | 99 % | 4,6 m | 7,9 m | 78,2 m | 68 | 2.171 | 67 |
| Cidade Ademar | 87.136 | 98 % | 3,9 m | 6,9 m | 60,2 m | 6 | 4.293 | 85 |
| Vila Prudente | 83.348 | 100 % | 4,3 m | 7,9 m | 111,3 m | 73 | 163 | 16 |
| Santo Amaro | 82.723 | 96 % | 3,9 m | 7,1 m | 120,4 m | 293 | 177 | 22 |
| Jacana-Tremembe | 82.186 | 98 % | 4,3 m | 7,6 m | 71,9 m | 19 | 3.585 | 27 |
| Vila Maria-Vila Guilherme | 81.893 | 99 % | 4,4 m | 7,6 m | 72,7 m | 30 | 186 | 31 |
| Lapa | 80.474 | 98 % | 4,7 m | 8,5 m | 101,7 m | 471 | 393 | 15 |
| Casa Verde-Cachoeirinha | 75.498 | 99 % | 4,2 m | 7,6 m | 79,4 m | 49 | 516 | 27 |
| Vila Mariana | 74.953 | 97 % | 5,1 m | 8,4 m | 93,9 m | 909 | 22 | 8 |
| Pinheiros | 74.497 | 96 % | 5,8 m | 10,4 m | 319,0 m | 1.564 | 21 | 1 |
| Ermelino Matarazzo | 73.426 | 100 % | 4,0 m | 7,3 m | 101,3 m | 6 | 977 | 16 |
| Sapopemba | 71.745 | 99 % | 4,7 m | 7,8 m | 107,9 m | 1 | 3.033 | 21 |
| Guaianases | 69.997 | 100 % | 3,7 m | 7,0 m | 52,9 m | 1 | 2.006 | 21 |
| Se | 55.444 | 99 % | 6,6 m | 26,5 m | 135,5 m | 1.330 | 25 | 5 |
| Jabaquara | 47.826 | 99 % | 3,9 m | 7,2 m | 76,5 m | 63 | 489 | 47 |
| Parelheiros | 38.241 | 95 % | 3,3 m | 5,8 m | 76,2 m | 1 | 1.345 | 28 |
| Cidade Tiradentes | 33.725 | 100 % | 3,6 m | 6,8 m | 36,4 m | 0 | 617 | 6 |
| Perus | 30.470 | 97 % | 3,9 m | 7,3 m | 47,9 m | 0 | 100 | 24 |
| Fora Do Municipio | 714 | 97 % | 3,5 m | 6,5 m | 11,8 m | 0 | 96 | 0 |
| **Total** | **2.817.745** | **98 %** | | | | **6.726** | **54.995** | **1076** |

Data: PMSP / GeoSampa, CC BY-SA 4.0. The last column counts HABISP favelas where GeoSampa footprints cover under 25 % of the polygon.

### Edge fix

The first version used simplified boundaries and left **3,229 buildings "outside"** every subprefeitura. With the full boundaries (`geosampa_reatribuir.py`, shapely): **2,450 went to the right subprefeitura** (mainly Parelheiros 592, M'Boi Mirim 529, Cidade Ademar 297, Butantã 284), **779 remain outside the municipal limit** (probably border and reservoirs; to be checked) and **368 buildings that were already assigned changed subprefeitura** thanks to the more accurate borders (e.g. 260 from Santana-Tucuruvi to Casa Verde-Cachoeirinha). Buildings outside every boundary but within 100 m of one are linked to the nearest and marked `limite: "proximo"`.

**Centroid fix (7 December 2026):** each building's centroid was computed with absolute UTM coordinates and was off by tens of metres on the north-south axis, which changed the subprefeitura and favela of buildings near borders. After recomputing the centroid with a local origin and redoing the reassignment: of the **3,229** buildings the first version left "outside", **2,515** go to a subprefeitura and **714** remain outside the municipal limit; **2,687** buildings that already had a subprefeitura changed subprefeitura (it was 368 before). GeoSampa buildings inside favelas go from 52,685 to **54,995**.

### Suspicious heights: flagged, not edited

Source data is untouched. Flags are in `correcoes-alturas-geosampa.csv` (GeoSampa data only, CC BY-SA) and OSM evidence is in a separate ODbL file, `conferencia-alturas-osm.csv`. Rules are in `Tools/city/alturas_conferir.py`:

| Flag | Count | Action |
|---|---:|---|
| Height > 300 m | 2 | **5,143 m** (Aricanduva, id 2619170): a decimal-point error; OSM has 5.143 m for the same building, so fix to about 5.1 m. **319 m** (Pinheiros, id 458010): impossible, no São Paulo building exceeds 175 m. |
| 180–300 m | 2 | Pinheiros, ids 457737 (297 m) and 458009 (248 m): probably a crane, mast or LiDAR error. Cap at 175 m until checked. |
| ≥ 100 m with footprint < 100 m² | 11 | Usually rooftop structures on downtown towers (antennas, tanks). Treat as masts. |
| ≥ 60 m with footprint < 30 m² | 81 | Same. |

**Cross-check against the tallest towers.** GeoSampa (2017 survey, updated 2020) **under-measures the tallest buildings** and **lacks buildings built after 2017**:

| Building | Known / OSM height | GeoSampa (max within 60 m) |
|---|---:|---:|
| Mirante do Vale | 170 m | 131 m |
| Edifício Altino Arantes (Banespa) | 161 m | 130 m |
| Centro Empresarial Nações Unidas, North Tower | 158 m | 136 m |
| Edifício Platina 220 (Tatuapé, delivered 2018) | 172 m | **6.8 m** (site / ground) |
| Figueira Altos do Tatuapé | 168 m (OSM) | 47 m |
| Faria Lima B32 Office Tower | 123 m (OSM) | 7 m |

So: use a manual correction list for the ~30 tallest towers, add a second source for post-2017 buildings, and note that OSM heights on tall buildings are mostly identical to GeoSampa (probably imported), so they are not an independent check (median OSM/GeoSampa ratio 1.0 over 15,388 pairs ≥ 30 m).

### The main gap: favelas

GeoSampa maps the formal city very well but **barely includes houses inside favelas**. The HABISP layer lists **397,408 households** in 1,697 favelas. Buildings seen by each source inside the polygons:

| Favela | Households (HABISP) | Area (ha) | GeoSampa | OSM | Microsoft | Google OB v3 | Google 2.5D Temporal 2023 (estimate) |
|---|---:|---:|---:|---:|---:|---:|---:|
| PARAISÓPOLIS | 17.159 | 74,8 | 104 | 3.414 | 1.065 | 6.683 | 7.859 |
| HELIÓPOLIS | 15.843 | 62,6 | 594 | 3 | 433 | 6.601 | 7.002 |
| SINHÁ | 3.500 | 16,5 | 874 | 892 | 32 | 1.832 | 1.924 |
| JARDIM JAQUELINE | 3.392 | 13,4 | 1 | 0 | 158 | 1.468 | 1.638 |
| JARDIM COLOMBO | 3.244 | 14,5 | 25 | 190 | 280 | 1.223 | 1.510 |
| JARDIM NORONHA I, II E III | 3.237 | 13,0 | 425 | 382 | 149 | 1.261 | 1.332 |
| PARQUE NOVO GRAJAÚ / JOÃO CABANAS | 2.500 | 30,7 | 14 | 10 | 136 | 529 | 570 |
| CAIXA D'AGUA | 2.500 | 8,1 | 159 | 157 | 72 | 1.159 | 1.130 |
| SAPÉ | 2.429 | 8,3 | 9 | 0 | 72 | 620 | 700 |
| JARDIM FIM DE SEMANA | 2.318 | 12,4 | 6 | 6 | 180 | 1.584 | 1.741 |
| PARANAPANEMA IV | 2.000 | 8,4 | 529 | 526 | 139 | 790 | 879 |
| SÃO REMO | 2.000 | 8,3 | 7 | 1 | 100 | 1.021 | 1.106 |
| **All 1,697 favelas** | **397.408** | | **54.995** | **49.264** | **31.573** | **249.894** | **271.470** |

| Source | Total in favelas | Per household | Median per household (favelas with ≥ 50 hh) | Favelas under 10 % | Favelas with zero |
|---|---:|---:|---:|---:|---:|
| GeoSampa (CC BY-SA 4.0) | 54.995 | 0.14 | 0.03 | 704 of 1114 | 438 |
| OpenStreetMap (ODbL) | 49.264 | 0.12 | 0.00 | 781 of 1114 | 844 |
| Microsoft Building Footprints (CDLA Permissive 2.0) | 31.573 | 0.08 | 0.06 | 753 of 1114 | 293 |
| **Google Open Buildings v3** (CC BY 4.0 or ODbL) | **249.894** (193.542 at confidence ≥ 0.70) | **0.63** | **0.61** | **13 of 1114** | 25 |
| **Google Open Buildings 2.5D Temporal** (Sentinel-2, 2023; CC BY 4.0 or ODbL) | 271.470 (2016: 234.578) | 0.68 | 0.66 | 15 of 1114 | 4 |

Reading:

- **Google Open Buildings v3 is the best footprint source** in favelas: it covers almost all of them (only 25 with zero) and has about 0.6 buildings per household, consistent with 2–3 storey buildings housing more than one family. Heliópolis: 6,601 (GeoSampa 594, Microsoft 433, OSM 3). Paraisópolis: 6,683 (GeoSampa 104, OSM 3,414, Microsoft 1,065). Each polygon carries area and confidence; confidence ≥ 0.70 is the recommended cut-off.
- **The 2.5D Temporal dataset** has no footprints (about 4 m effective resolution) but gives **mean height and built fraction** per favela and year, and shows growth: +16 % buildings across all favelas from 2016 to 2023 (234,578 → 271,470).
- **Parameters for procedural housing** (median of the 593 favelas over 1 ha): site coverage **65 %** (p10–p90: 38–77 %; Heliópolis 70 %), mean height **7.5 m** (6.2–9.6 m; Heliópolis 8.8 m, about 3 storeys), typical building footprint **42 m²** (17–99 m²).
- **OSM** is very uneven (844 favelas with zero buildings; some districts have almost no buildings at all, e.g. Freguesia-Brasilândia 1,449 and Cidade Ademar 502 versus about 90k in GeoSampa). Use it for streets, alleys and names, not buildings.
- **Microsoft** is the weakest (0.08 per household): use only to cross-check.

City-wide comparison by subprefeitura (Google counts more than GeoSampa because it splits buildings within a lot and includes favelas):

| Subprefeitura | GeoSampa | OSM | Google OB v3 | Google OB v3 (conf. ≥ 0.70) |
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

### Recommended approach for favelas

1. **Formal buildings and consolidated streets:** GeoSampa (footprint + height), corrected with the flags above.
2. **Inside each HABISP polygon:** Google Open Buildings v3 at confidence ≥ 0.70 as the base footprint, with GeoSampa where it exists (GeoSampa wins; overlapping Google footprints are dropped). Each layer stays in its own file with its own credit.
3. **Height:** the favela's 2.5D Temporal mean or 7.5 m (≈ 3 storeys) by default, with ±1 storey random variation; GeoSampa where available.
4. **Procedural fill (PCG)** where footprints are still sparse (under 0.2 buildings per household, or under 25 % built): fill the polygon to the **median 65 % coverage** with 17–99 m² buildings (median 42 m²) in attached rows with **1–2 m alleys**, and a building count of about **0.6 × households**.
5. **Alleys and names:** OSM streets; other alleys from the gaps between Google/2.5D footprints and from **collective mapping with residents**.
6. **Re-check on every data update**, and credit clearly which footprints are satellite-derived and which are procedurally generated.

Per-favela numbers are in `cobertura-favelas.csv` (outside Git). The scripts are in [`Tools/city`](../../Tools/city/README.md).

Proposed order: Centre (Sé) → nearby West/South (Pinheiros, Vila Mariana) → Ipiranga–Heliópolis corridor → South (Campo Limpo/Paraisópolis, M'Boi Mirim, Capela do Socorro, Parelheiros) → East (Mooca, Penha, Itaquera, Guaianases, Cidade Tiradentes, São Mateus…) → North (Santana, Freguesia/Brasilândia, Perus…) → West (Butantã, Lapa).

## 5. How to contribute

- **Run the scripts** and check the numbers for a subprefeitura you know.
- **Walk and describe** a street stretch in the format of the [Paulista walkthrough](CAMINHAMENTO-PAULISTA.md) (Portuguese; English contributions welcome).
- **Map in OpenStreetMap** (alleys, street names, heights), following OSM rules: nothing copied from Google.
- **Your own photos** of façades and materials (CC0 or CC BY) for Stage 2.
- **Model landmarks** in Blender under a free licence.
- Never push downloaded data, paid or Epic assets, or keys to the repository.

Open an issue or a pull request on GitHub, in Portuguese or English.
