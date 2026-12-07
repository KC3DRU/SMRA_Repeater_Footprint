# SMRA Repeaters (Signal Server propagation maps)

Coverage maps for Southern Maryland Repeater Association (SMRA) repeaters, generated with the
Signal Server propagation simulator (this repo, derived from the CloudRF Signal-Server project).

**What this project makes:** 5 coverage GeoTIFFs (440 / 146 / 143 MHz, ~3600 m resolution, EPSG:4326)
plus a QGIS project (`SMRA_Repeaters.qgz`) with a grayscale OpenTopoMap base map,
county lines, repeater sites, and the EOC reference layer.

## Quick start

```bash
# 1. 5 projections (see docs/REDO_INSTRUCTIONS.md for the full per-site commands)
./run_signal.sh -lat 40.30553 -lon -77.006999 -f 440 -txh 140 -erp 100 -rxh 6 -o SMRA_Repeaters/LambsGap_440
# ... (run the other 4 in the same style)

# 2. Build the QGIS project
QT_QPA_PLATFORM=offscreen python3 QGIS_scripts/build_qgis.py

# 3. Open SMRA_Repeaters.qgz in QGIS
```

Full redo guide (all 5 commands, provenance, prerequisites): [docs/REDO_INSTRUCTIONS.md](docs/REDO_INSTRUCTIONS.md)

## Layer inventory (SMRA_Repeaters.qgz, EPSG:3857)

| Layer | What it is |
|-------|-----------|
| 98 - Gray Basemap | OpenTopoMap XYZ tiles (`https://a.tile.opentopomap.org/{z}/{x}/{y}.png`), saturation=-100 grayscale filter, 33% opacity |
| 91 - EOC 440 | `SMRA_Repeaters/EOC_440.tif` — EOC site regenerated at 440 MHz (100 ft / 50 W ERP / rx 6 ft, ~86 MB, EPSG:4326) |
| 90 - EOC | `SMRA_Repeaters/EOC.tif` — EOC site at 146 MHz (100 ft / 50 W ERP / rx 6 ft, ~86 MB, EPSG:4326) |
| 80 - Lambs Gap 443 | `SMRA_Repeaters/LambsGap_440.tif` |
| 80 - 3 Squares Hollow 146 | `SMRA_Repeaters/3SquaresHollow_146.tif` |
| 80 - 3 Squares Hollow 444 | `SMRA_Repeaters/3SquaresHollow_440.tif` |
| 80 - South Mtn 143 | `SMRA_Repeaters/SouthMtn_143.tif` |
| 80 - South Mtn 440 | `SMRA_Repeaters/SouthMtn_440.tif` |
| 70 - County Lines | `SMRA_Repeaters/county_lines.gpkg` — 8 PA counties (outline only) |
| 60 - Repeater Sites | `SMRA_Repeaters/repeater_sites.gpkg` — 3 points |

Repeater rasters are individually toggleable. On open, only the flagship South Mtn 143 projection plus
the base map, sites and county lines are visible; all other layers are hidden but toggleable.

Key styles: raster opacity 0.5 (projections + EOC); County labels: Sans Serif 17pt, weight 75, white 1.2mm halo;
Repeater labels: Sans Serif 12pt, weight 75, RED text (#ff0000), white 1.2mm halo; radio-tower marker (10 mm, dark-red fill + white stroke).

County gpkg provenance: `/home/rick/data/research/smraMap/data/boundaries.gpkg`, layer `pa_counties`, GEOID list in docs/REDO_INSTRUCTIONS.md.

Base map: OpenTopoMap XYZ tiles, grayscale (saturation -100 raster filter), fixed subdomain `a` (QGIS XYZ sources don't support the `{s}` subdomain template).

## Credits / license

This repo is derived from the CloudRF Signal Server project (forked from SPLAT!, which was deleted upstream; see the original upstream notes in git history / the prior README). See [LICENSE.txt](LICENSE.txt) for the GPLv2 license. Not affiliated with or endorsed by SMRA or any repeater owner. Signal Server is an open-source RF propagation simulator; output accuracy depends on input DEM/clutter quality. See the REDO guide for exact reproduction steps.
