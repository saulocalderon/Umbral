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

Status: the script was tested on synthetic data and the Google side is already built (193,350 buildings with confidence ≥ 0.70 inside favelas). The merge with the 2,817,745 GeoSampa buildings and the final per-subprefeitura numbers will be published here after the full run.

## 4. Coverage by subprefeitura

Full GeoSampa inventory (`geoportal:edificacao`), downloaded on 6 December 2026: **2,817,745 buildings, 98 % with height**. Each building is assigned to a subprefeitura by its centroid against the official boundaries **without simplification**. Number format in the tables is Brazilian (`1.000` = one thousand, `4,0` = 4.0).

| Subprefeitura | Buildings | With height | Median | P90 | Max | ≥ 50 m | In favelas | Favelas with < 25 % built |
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

Data: PMSP / GeoSampa, CC BY-SA 4.0. The last column counts HABISP favelas where GeoSampa footprints cover under 25 % of the polygon.

### Edge fix

The first version used simplified boundaries and left **3,229 buildings "outside"** every subprefeitura. With the full boundaries (`geosampa_reatribuir.py`, shapely): **2,450 went to the right subprefeitura** (mainly Parelheiros 592, M'Boi Mirim 529, Cidade Ademar 297, Butantã 284), **779 remain outside the municipal limit** (probably border and reservoirs; to be checked) and **368 buildings that were already assigned changed subprefeitura** thanks to the more accurate borders (e.g. 260 from Santana-Tucuruvi to Casa Verde-Cachoeirinha). Buildings outside every boundary but within 100 m of one are linked to the nearest and marked `limite: "proximo"`.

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
| **All 1,697 favelas** | **397.408** | | **52.685** | **49.264** | **31.573** | **249.894** | **271.470** |

| Source | Total in favelas | Per household | Median per household (favelas with ≥ 50 hh) | Favelas under 10 % | Favelas with zero |
|---|---:|---:|---:|---:|---:|
| GeoSampa (CC BY-SA 4.0) | 52.685 | 0.13 | 0.05 | 700 of 1114 | 239 |
| OpenStreetMap (ODbL) | 49.264 | 0.12 | 0.00 | 781 of 1114 | 844 |
| Microsoft Building Footprints (CDLA Permissive 2.0) | 31.573 | 0.08 | 0.06 | 753 of 1114 | 293 |
| **Google Open Buildings v3** (CC BY 4.0 or ODbL) | **249.894** (193.542 at confidence ≥ 0.70) | **0.63** | **0.61** | **13 of 1114** | 25 |
| **Google Open Buildings 2.5D Temporal** (Sentinel-2, 2023; CC BY 4.0 or ODbL) | 271.470 (2016: 234.578) | 0.68 | 0.66 | 15 of 1114 | 4 |

Reading:

- **Google Open Buildings v3 is the best footprint source** in favelas: it covers almost all of them (only 25 with zero) and has about 0.6 buildings per household, consistent with 2–3 storey buildings housing more than one family. Heliópolis: 6,601 (GeoSampa 571, Microsoft 433, OSM 3). Paraisópolis: 6,683 (GeoSampa 110, OSM 3,414, Microsoft 1,065). Each polygon carries area and confidence; confidence ≥ 0.70 is the recommended cut-off.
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
