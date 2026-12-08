🇺🇸 English | 🇧🇷 [Português](TESTE-MASP.md) · [Mapping](README.md)

# MASP visual test in Unreal

<p align="center"><img src="../img/masp-teste-paulista.png" alt="MASP built in Unreal Engine 5.8, seen from the Avenida Paulista sidewalk opposite Trianon Park." width="100%"></p>

*MASP in Unreal Engine 5.8 (level `/Game/Umbral/Testes/L_MASP`), seen from the Avenida Paulista sidewalk. This is a draft of shapes and positions, with no finishing yet.*

## What this test is

Before continuing the city mapping, we ran a visual test: building **MASP** inside Unreal to see how the city will look in the game. The scene has:

- **MASP** at its published dimensions: the 70 m free span, the four red pillars and two red roof beams, and the suspended glass box;
- the belvedere (the plaza under the span), Avenida Paulista and the surrounding streets;
- about 880 volumes of neighbouring buildings, in shades of grey, and the trees of Trianon Park;
- simple afternoon light, sky and fog.

The scripts are in [`Tools/unreal/masp-teste`](../../Tools/unreal/masp-teste/README.md).

## How to run it

Requirements: Windows, **Unreal Engine 5.8** with the Umbral project, and Python 3 with `shapely` 2.x to prepare the scene.

1. **Enable the Python plugins** in the editor (Edit > Plugins): *Python Editor Script Plugin* and *Editor Scripting Utilities*. This change to `Umbral.uproject` stays **on your machine only** and does not go into Git.
2. **Download the area around MASP from OpenStreetMap** with the [`overpass_masp.ql`](../../Tools/unreal/masp-teste/overpass_masp.ql) query (Overpass API) and save it as `osm.json` in a working folder **outside the repository** (for example, next to the project folder).
3. **Prepare the scene:**
   ```powershell
   python Tools\unreal\masp-teste\prep_scene.py --osm <working-folder>\osm.json --out <working-folder>\scene.json
   ```
4. **Build the level:**
   ```powershell
   .\Tools\unreal\masp-teste\run_masp.ps1 -Mode build
   ```
   The script installs the `init_unreal.py` dispatcher into `Content\Python\` (a local folder), creates the `RUN_MASP.flag` flag and opens the editor. The editor runs the script by itself on startup. We do not use `-ExecutePythonScript`, because it closes the editor when the script finishes.
5. **Screenshots only**, of an already built level: `.\Tools\unreal\masp-teste\run_masp.ps1 -Mode shots` (`SHOTS_MASP.flag`).

To walk around the scene in the editor: click the viewport, hold the right mouse button and use **W, A, S, D** (Q and E move down and up).

## Data sources

- **OpenStreetMap**: footprints and heights of neighbouring buildings, streets and parks, plus the MASP footprint and orientation (way 1370081491). **© OpenStreetMap contributors**, licence **ODbL 1.0**: https://www.openstreetmap.org/copyright
- **Published MASP dimensions** (designed by Lina Bo Bardi): 70 m free span, pillars, beams and glass box.

The OSM extracts and the generated `scene.json` **do not go into Git**: everyone generates their own. The licence and source-separation rules are in [FONTES-E-ATRIBUICAO.md](FONTES-E-ATRIBUICAO.md) (Portuguese). The generated level lives in `Content/`, which is also local.

## Known gaps

- The middle red beams and the coffered concrete ceiling under the span.
- The descent to Avenida 9 de Julho.
- The real colours of the neighbouring buildings, which are grey boxes for now.
- Real materials (concrete, glass reflecting the street, asphalt), and tuned lighting and camera.
- The editor axis widget (gizmo) shows in the corner of the image.

## Next steps

- Build the **whole Avenida Paulista**, from Consolação to Paraíso, past Rua Augusta, in the same style as this test, with the real buildings and each one's height.
- Later, do the **finishing and lighting** all at once.
