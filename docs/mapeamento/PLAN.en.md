🇧🇷 [Português](PLANO.md) | 🇺🇸 English · [Roadmap](../../ROADMAP.en.md) · [Sources and attribution (pt)](FONTES-E-ATRIBUICAO.md)

# São Paulo city mapping plan

**Stage 1 of the [roadmap](../../ROADMAP.en.md): map the whole city as it really is.** Every building, house, street, alley (*viela*) and landmark in all 32 subprefeituras (boroughs), from the centre to the outskirts and favelas. Appearance patterns (Stage 2) and weighted birth (Stage 3) come only after that.

## 1. Data sources

| Source | Content | Licence | Verdict |
|---|---|---|---|
| **GeoSampa** (São Paulo City Hall) — WFS `geoportal:edificacao` | 2,817,745 buildings, footprint + measured height (`qt_altura_edificacao`), SIRGAS 2000 / UTM 23S (EPSG:31983) | CC BY-SA 4.0 | **Main building source. Can ship in the game.** |
| GeoSampa — other layers | subprefeitura, distrito_municipal, favelas/núcleos/loteamentos/cortiços (HABISP), lots, sidewalks, trees, 2020 DTM/DSM | CC BY-SA 4.0 (check per layer) | Can ship. |
| **OpenStreetMap** | streets, alleys, names, landmarks, POIs | ODbL 1.0 | **Main source for streets and names. Can ship.** |
| Google Open Buildings v3 / Microsoft Building Footprints | satellite footprints | CC BY 4.0 or ODbL / CDLA Permissive 2.0 | Can ship, to fill gaps (favelas). |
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

## 4. Coverage by subprefeitura

Full GeoSampa inventory (`geoportal:edificacao`), downloaded on 6 December 2026: **2,817,745 buildings, 98 % with height**. Each building was assigned to a subprefeitura by its centroid. "Fora" (outside) means 3,229 buildings on the edge that fell outside the simplified boundaries. Number formatting below is Brazilian (1.000 = one thousand; 4,0 = 4.0).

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

Data: PMSP / GeoSampa, CC BY-SA 4.0. The last column counts HABISP favelas where footprints cover under 25 % of the polygon, which signals a gap. Some heights are wrong (5,143 m in Aricanduva, 319 m in Pinheiros), so anything over 180 m needs a manual check.

**Main gap: favelas.** GeoSampa maps the formal city very well but **barely includes the houses inside favelas**:

- HABISP lists **397,408 households** in 1,697 favelas, while GeoSampa has only **52,688 buildings** inside them;
- Heliópolis has 15,843 households and 571 buildings;
- Paraisópolis has 17,159 households and 110 buildings.

Microsoft footprints do not fix this either: they have 31,573 buildings inside favelas, because they merge adjoining roofs. Next steps:

1. test Google Open Buildings v3;
2. check OSM;
3. collective field mapping with residents;
4. meanwhile, rule-based (PCG) housing generated from area, household count and known alleys.

Proposed order: Centre (Sé) → nearby West/South (Pinheiros, Vila Mariana) → Ipiranga–Heliópolis corridor → South (Campo Limpo/Paraisópolis, M'Boi Mirim, Capela do Socorro, Parelheiros) → East (Mooca, Penha, Itaquera, Guaianases, Cidade Tiradentes, São Mateus…) → North (Santana, Freguesia/Brasilândia, Perus…) → West (Butantã, Lapa).

## 5. How to contribute

- **Run the scripts** and check the numbers for a subprefeitura you know.
- **Walk and describe** a street stretch in the format of the [Paulista walkthrough](CAMINHAMENTO-PAULISTA.md) (Portuguese; English contributions welcome).
- **Map in OpenStreetMap** (alleys, street names, heights), following OSM rules: nothing copied from Google.
- **Your own photos** of façades and materials (CC0 or CC BY) for Stage 2.
- **Model landmarks** in Blender under a free licence.
- Never push downloaded data, paid or Epic assets, or keys to the repository.

Open an issue or a pull request on GitHub, in Portuguese or English.
