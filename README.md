# Gazipaşa 3D Map

[**Open the live map**](https://gazipasa-3d.safalex.chatgpt.site) · [Türkçe](docs/README.tr.md) · **English** · [Deutsch](docs/README.de.md) · [Polski](docs/README.pl.md) · [Русский](docs/README.ru.md)

Explore Gazipaşa, GZP Airport and the Mediterranean coast in Antalya, Türkiye. The map covers 10.7 × 10.9 km and shows runway 08/26, the passenger terminal, the D400 highway, town neighbourhoods, and Selinus and Koru beaches.

![3D view of Gazipaşa and GZP Airport](output/Gazipasa-GZP-preview.png)

## Explore and download

| File | How to use it |
| --- | --- |
| [Offline HTML map](output/Gazipasa-GZP-3D.html) | Download and open in a current browser with WebGL. Drag to orbit, scroll or pinch to zoom, and use Shift + drag to pan on desktop. |
| [Blender project](output/Gazipasa-GZP-3D.blend) | Open in Blender 4.3.2. Terrain, roads, buildings and the airport are grouped in collections. There are cameras for the full map and a close-up of GZP. |
| [glTF 2.0 model](output/Gazipasa-GZP-3D-glb.zip) | Unzip the self-contained GLB to import the meshes and materials into another 3D editor or engine. |

Select Türkçe, English, Deutsch, Polski or Русский from the map's language menu. The map starts in a supported browser language and saves your choice. Use the controls to jump to the airport, town centre or either beach and toggle buildings, roads and labels.

## Coverage and data

- WGS84 bounds in west, south, east, north order are 32.235° E, 36.233° N, 32.354° E and 36.331° N. Scene coordinates are in metres relative to 32.2945° E, 36.2820° N.
- Terrain elevations are exaggerated 1.65×. Roads and runway markings are stylised. Most building heights are estimates, with footprints taken from map data.
- Footprints, roads and shoreline come from [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The generator scripts rebuild the derived map layers from OSM.
- Elevations come from [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) with [provider attribution](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). The runway grade is modelled using the [DHMİ aerodrome chart](https://www.dhmi.gov.tr/AIPDocuments/LT_AD_2_LTFG_ADC_en.pdf).
- The browser map uses [Three.js](https://threejs.org/) under the MIT license. The license text is included in [the source](generator/three-LICENSE) and the downloadable HTML.

## Build from source

Run from the repository root with Python 3.11+ and Blender 4.3.

```bash
python3 -m pip install -r generator/requirements.txt
mkdir -p generator/data output
python3 generator/download.py
python3 generator/build_data.py
python3 generator/pack_viewer.py
blender -b --python-exit-code 1 --python generator/make_blender.py
blender -b output/Gazipasa-GZP-3D.blend --python-exit-code 1 --python generator/export_glb.py
```

Add `--site-directory dist` to the viewer build for a static website. The website loads compressed map data as a separate binary asset. The standalone HTML embeds the data for offline use. The generator downloads current map data, so later builds can differ.

## Use in a game project

The GLB can serve as source geometry for an original map. A playable scene would still need streaming regions, levels of detail, collisions and testing, starting with the drive from GZP terminal to the D400. A GTA VI port depends on compatible game import tools becoming available.
