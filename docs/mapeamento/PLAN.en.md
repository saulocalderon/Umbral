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

The city-wide inventory is being generated; the per-subprefeitura table (building count, with height, median and max, and favela gaps) will be added to the [Portuguese plan](PLANO.md#4-cobertura-por-subprefeitura) when it finishes. The Paulista → Heliópolis corridor is already mapped in detail from OSM (about 55k buildings); OSM is very incomplete in the Heliópolis alleys, so GeoSampa is used there.

Proposed order: Centre (Sé) → nearby West/South (Pinheiros, Vila Mariana) → Ipiranga–Heliópolis corridor → South (Campo Limpo/Paraisópolis, M'Boi Mirim, Capela do Socorro, Parelheiros) → East (Mooca, Penha, Itaquera, Guaianases, Cidade Tiradentes, São Mateus…) → North (Santana, Freguesia/Brasilândia, Perus…) → West (Butantã, Lapa).

## 5. How to contribute

- **Run the scripts** and check the numbers for a subprefeitura you know.
- **Walk and describe** a street stretch in the format of the [Paulista walkthrough](CAMINHAMENTO-PAULISTA.md) (Portuguese; English contributions welcome).
- **Map in OpenStreetMap** (alleys, street names, heights), following OSM rules: nothing copied from Google.
- **Your own photos** of façades and materials (CC0 or CC BY) for Stage 2.
- **Model landmarks** in Blender under a free licence.
- Never push downloaded data, paid or Epic assets, or keys to the repository.

Open an issue or a pull request on GitHub, in Portuguese or English.
