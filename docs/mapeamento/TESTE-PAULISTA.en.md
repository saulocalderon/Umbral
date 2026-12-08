🇺🇸 English | 🇧🇷 [Português](TESTE-PAULISTA.md) · [Mapping](README.md)

# Avenida Paulista in Unreal: from Consolação to Paraíso

<p align="center"><img src="../img/paulista-v3-masp-rua.jpg" alt="Avenida Paulista in Unreal Engine 5.8, version 3: the MASP with its red structure and glass box, seen from the sidewalk, with simple building volumes and ball-shaped trees." width="100%"></p>

*Version 3 (simple volumes), from the sidewalk of Avenida Paulista in front of the MASP. Buildings are still plain boxes and trees are green balls.*

<p align="center"><img src="../img/paulista-v3-gazeta.jpg" alt="Avenida Paulista in Unreal Engine 5.8, version 3, near the Gazeta building: the avenue with its grass median and rows of trees between light-coloured towers." width="100%"></p>

*Version 3, near the Gazeta building: the avenue, the median and the rows of trees.*

## What this is

After the [MASP visual test](TESTE-MASP.en.md), we built the **whole Avenida Paulista**, from Consolação to Paraíso (Praça Oswaldo Cruz), past Rua Augusta, about one block deep on each side. That is about 2.7 km of avenue. There are two versions:

| | Version 3 (simple volumes) | Version 4 (real footprints) |
|---|---|---|
| Unreal level | `/Game/Umbral/Testes/L_Paulista` | `/Game/Umbral/Testes/L_Paulista_v4` |
| Buildings | 12,754 oriented boxes cut from OpenStreetMap footprints, with random solid colours | 6,726 real footprints from the unified layer (GeoSampa), extruded to their real height; OpenStreetMap fills 98 gaps |
| Facades | flat colour | window grid per floor (about 2.9 m for homes, 3.6 m for offices), in four types: punched windows, horizontal bands, glass curtain wall and plain wall; shopfront glass on the ground floor |
| Colours | random light palette | OpenStreetMap colour tags (5 buildings), colour pilot (7) and the São Paulo palette (`paleta_fallback.json`) for the rest |
| Landmarks | Conjunto Nacional, Gazeta (with antenna), Casa das Rosas | the same, plus **FIESP** (Av. Paulista 1313, a tower that narrows towards the top) and Itaú Cultural |
| Trees | 789, a trunk with three balls | 11,701: 4,545 at real positions (GeoSampa layer `geoportal:arvore`), 54 from OpenStreetMap and 7,102 placed inside the tree-cover areas mapped by GeoSampa (927 of them in the denser Trianon) |
| Tree shapes | ball | 9 procedural shapes, 2 variants each: tipuana, sibipiruna, yellow, purple and green ipê, palm, small street tree, forest tree and quaresmeira |
| Streets | avenue with median, cross streets, sidewalks | asphalt, sidewalks with curbs, grass median and dashed lane lines |
| Performance | 23,529 separate actors (Windows warned about low memory) | buildings and streets merged into 82 meshes (one building mesh and one street mesh per 400 m square, with Nanite); trees instanced |
| Status | **ran** in Unreal; images above | **not yet tested in Unreal**: the test computer went offline during the run |

The **detailed MASP** from the earlier test (red pillars and beams, glass box, coffered ceiling) is kept in both versions. Lighting is the same; the finish comes later, all at once.

### Snack bar at Av. Paulista 1000

Version 4 has a snack-bar storefront on the ground floor of **Edifício Paulista Mil** (Av. Paulista 1000), on the side facing the avenue: glass front, red band with yellow trim, red canopy and a generic **"LANCHONETE"** text sign. We do not use the McDonald's logo or the golden arches (trademark).

OpenStreetMap does **not confirm** a McDonald's at number 1000. It lists McDonald's on Av. Paulista at numbers 810, 1811 and 2034, and others nearby on Rua Augusta 1858 and Rua Pamplona 734. Number 1000 appears as "Edifício Paulista Mil". The storefront was placed at 1000 on request; if the right address is another one, it is easy to move.

## How to run

Requirements: Windows, **Unreal Engine 5.8** with the Umbral project, Python 3 with `numpy`, `shapely` 2.x and `pyproj`. The scripts are in [`Tools/unreal/paulista`](../../Tools/unreal/paulista/README.md).

1. **Enable the Python plugins** in the editor (Edit > Plugins): *Python Editor Script Plugin* and *Editor Scripting Utilities*. This change to `Umbral.uproject` stays on your machine only.
2. **Download OpenStreetMap** for the corridor (tiles, avenue axis and trees/addresses):
   ```powershell
   python Tools\unreal\paulista\fetch_osm_tiles.py --out <data-folder> --extra
   ```
3. **Version 3:** merge the tiles into `paulista_scene.json`:
   ```powershell
   python Tools\unreal\paulista\prep_paulista.py --data <data-folder>
   ```
4. **Version 4:** on the computer that has the unified layer and access to GeoSampa, clip the buildings and download the tree and tree-cover layers:
   ```powershell
   python Tools\unreal\paulista\coleta.py --assets C:\UmbralAssets --out <data-folder>\dados
   python Tools\unreal\paulista\prep_v4.py --data <data-folder>
   python Tools\unreal\paulista\trees_v4.py --out <data-folder>\out
   ```
5. **Build the level:**
   ```powershell
   .\Tools\unreal\paulista\run_paulista.ps1 -Version v3 -DataDir <data-folder>
   .\Tools\unreal\paulista\run_paulista.ps1 -Version v4 -DataDir <data-folder>
   ```
   The script installs the `init_unreal.py` dispatcher into `Content\Python\` (a local folder), copies the data into the working folder and starts a watchdog that closes and reopens the editor with the `v3.flag` or `v4.flag` flag. The editor stays open on the level at the end. We do not use `-ExecutePythonScript`, because it closes the editor when the script finishes.

To walk around the scene: click in the viewport, hold the right mouse button and use **W, A, S, D** (Q and E go down and up).

## Data sources

- **Prefeitura do Município de São Paulo — GeoSampa**, licence **CC BY-SA 4.0**: building footprints and heights (unified building layer) and the tree (`geoportal:arvore`) and tree-cover (`geoportal:cobertura_vegetal`) layers. https://geosampa.prefeitura.sp.gov.br
- **OpenStreetMap**: streets, parks, avenue axis, names and addresses, building colours where tagged, and trees. **© OpenStreetMap contributors**, licence **ODbL 1.0**: https://www.openstreetmap.org/copyright
- **Fallback colour palette** (`paleta_fallback.json`): our own proposal, not yet checked in the field.

Licence rules are in [FONTES-E-ATRIBUICAO.md](FONTES-E-ATRIBUICAO.md). Extracts, generated meshes and levels stay **outside Git**. No Google Street View, Esri or Bing imagery was used as data.

## What is still missing

- **Testing version 4 in Unreal** and checking the images.
- The terrain is flat: there is no real relief of the avenue.
- Most building colours come from the palette, not from the real colour.
- Most tree species are drawn from a typical São Paulo street mix: only 106 GeoSampa points name the species. Trees placed inside the mapped tree-cover areas are an estimate of position.
- Lighting and finish (real materials) come later.
