# SMRA Repeaters (Signal Server propagation maps)

Coverage maps for South Mountain Radio Amateurs (SMRA, N3TWT.org) repeaters, generated with the
Signal Server propagation simulator (this repo, derived from the CloudRF Signal-Server project).

**What this project makes:** 5 coverage GeoTIFFs (443 / 146 / 143 MHz, ~3600 m resolution, EPSG:4326)
plus a QGIS project (`SMRA_Repeaters.qgz`) with a grayscale OpenTopoMap base map,
county lines, repeater sites, the EOC reference layer, and coverage rasters drawn as
single-hue stepped ramps (blue = Lambs Gap, orange = 3 Squares Hollow, red = South Mtn,
purple = EOC) — dark red = strong signal, pale = weak.
Signals below -110 dBm are cleared as no-coverage (nothing a typical HT/mobile can hear),
and every layer starts collapsed in the legend so the cuts can be expanded on demand.

## Quick start

```bash
# 1. 5 projections (see docs/REDO_INSTRUCTIONS.md for the full per-site commands)
./run_signal.sh -lat 40.30553 -lon -77.006999 -f 440 -txh 140 -erp 100 -rxh 6 -o SMRA_Repeaters/LambsGap_440
# ... (run the other 4 in the same style)

# 2. Build class-index intensity rasters (decodes each raster's .dcf palette)
python3 QGIS_scripts/build_intensity_rasters.py

# 3. Build the QGIS project
QT_QPA_PLATFORM=offscreen python3 QGIS_scripts/build_qgis.py

# 4. Open SMRA_Repeaters.qgz in QGIS

# 5. Build the US Letter landscape print report (PDF, one page per combo + methodology pages)
python3 QGIS_scripts/build_report.py
```

## Print report

`python3 QGIS_scripts/build_report.py` produces `SMRA_Repeaters/SMRA_Repeater_Coverage_Report.pdf`,
a US Letter landscape (11 x 8.5 in) report: a cover page (with the club logo), a
Methodology page, a Propagation Modeling & Software page, and one page per site x frequency
combination (map zoomed to contain the 8 PA counties, rasters at full opacity, county lines +
propagation estimates only — no basemap).
Footers carry KC3DRU, the current date, and the Pi.Dev / Inkling-2-Mini attribution.

Full redo guide (all 5 commands, provenance, prerequisites): [docs/REDO_INSTRUCTIONS.md](docs/REDO_INSTRUCTIONS.md)

## CalTopo exports

`python3 QGIS_scripts/export_caltopo.py` produces `CalTopo_exports/` (gitignored):

- 7 RGBA GeoTIFFs — one per site x frequency combination — with the exact stepped color ramp baked
  in (class 0 pale = weak, class 3 dark = strong, nodata = transparent alpha 0), EPSG:4326 with the
  source geotransform preserved, DEFLATE-compressed, each well under CalTopo's 40 MB map-sheet limit.
  Names: `LambsGap_440_propagation.tif`, `3SquaresHollow_146_propagation.tif`,
  `3SquaresHollow_440_propagation.tif`, `SouthMtn_143_propagation.tif`,
  `SouthMtn_440_propagation.tif`, `EOC_146_propagation.tif`, `EOC_440_propagation.tif`.
- `Repeater_Sites.geojson` — 4 WGS84 markers (3 repeaters + EOC 2M Tower) with names and metadata
  (type, frequency(ies), ERP, antenna heights, lat/lon).

**Import into CalTopo** (needs a Pro/Desktop/Team account): upload the `.tif`s via the
**+ Add → Map Sheet** flow — CalTopo auto-aligns files with geospatial info (the GeoTIFFs carry
`EPSG:4326` with axis-aware axis mapping 2,1, so no manual alignment is needed). Import the
GeoJSON via **Map Objects → Import** (markers and folders are preserved).

Each map sheet is a toggleable object in the Map Sheets folder; sites appear in their own folder.
This is the exact recipe that avoids the old manual-alignment offset problem — do not hand-crop or
re-encode these exports; import them as-is.

## Layer inventory (SMRA_Repeaters.qgz, EPSG:3857)

| Layer | What it is |
|-------|-----------|
| 98 - Gray Basemap | OpenTopoMap XYZ tiles (`https://a.tile.opentopomap.org/{z}/{x}/{y}.png`), saturation=-100 grayscale filter, 20% opacity |
| 91 - EOC 440 | `SMRA_Repeaters/EOC_440_intensity.tif` — EOC site at 440 MHz; class-indexed intensity raster, purple ramp, 50% opacity |
| 90 - EOC | `SMRA_Repeaters/EOC_intensity.tif` — EOC site at 146 MHz; class-indexed intensity raster, purple ramp, 50% opacity |
| 80 - Lambs Gap 443 | `SMRA_Repeaters/LambsGap_440_intensity.tif` — blue ramp (dark = strong), 50% opacity |
| 80 - 3 Squares Hollow 146 | `SMRA_Repeaters/3SquaresHollow_146_intensity.tif` — orange ramp, 50% opacity |
| 80 - 3 Squares Hollow 444 | `SMRA_Repeaters/3SquaresHollow_440_intensity.tif` — orange ramp, 50% opacity |
| 80 - South Mtn 143 | `SMRA_Repeaters/SouthMtn_143_intensity.tif` — red ramp (flagship), 50% opacity |
| 80 - South Mtn 440 | `SMRA_Repeaters/SouthMtn_440_intensity.tif` — red ramp, 50% opacity |
| 70 - County Lines | `SMRA_Repeaters/county_lines.gpkg` — 8 PA counties (outline only) |
| 60 - Repeater Sites | `SMRA_Repeaters/repeater_sites.gpkg` — 3 points |

Repeater rasters are individually toggleable. On open, only the flagship South Mtn 143 projection plus
the base map, sites and county lines are visible; all other layers are hidden but toggleable.
All layers open collapsed in the legend — expand a layer to see its dBm classes.

Key styles: raster opacity 0.5 (each layer); County labels: Sans Serif 17pt, weight 75, white 1.2mm halo;
Repeater labels: Sans Serif 12pt, weight 75, RED text (#ff0000), white 1.2mm halo; radio-tower marker (10 mm, dark-red fill + white stroke).

## How the raster layers render

Each projection `.tif` (the RGB image signalserver writes) is decoded to its underlying signal level
(nearest palette entry in the sibling `.dcf`) and re-written as a single-band **uint8 class index**
GeoTIFF (`<stem>_intensity.tif`, values 0..3, 255 = no coverage) by
`QGIS_scripts/build_intensity_rasters.py`. The layer draws that raster with a stepped
`QgsPalettedRasterRenderer` — 4 classes, dark = strong, pale = weak, single hue per site:

| Site | Hue | Ramp (pale → dark) |
|------|-----|---------------------|
| Lambs Gap 443 | Blue | `#eaf3ff` → `#0a3a8c` |
| 3 Squares Hollow 146/444 | Orange | `#fff2e3` → `#d64e00` |
| South Mtn 143/440 (flagship) | Red | `#ffe5e1` → `#b81919` |
| EOC (146/440) | Purple | `#f2e9fb` → `#5f2a86` |

Each class groups 3 of the original 10 dB bands (30 dB per class); the class color is the middle color of
the grouping and the label reads e.g. "Layer 0, (-110) - (-90)". Pixels decoded below -110 dBm are cleared
to transparent (nothing usable to hear).

Note: the `.tif`s are the raw signalserver renders; the `._intensity.tif` files are derived build artifacts.

County gpkg provenance: `/home/rick/data/research/smraMap/data/boundaries.gpkg`, layer `pa_counties`, GEOID list in docs/REDO_INSTRUCTIONS.md.

Base map: OpenTopoMap XYZ tiles, grayscale (saturation -100 raster filter), fixed subdomain `a` (QGIS XYZ sources don't support the `{s}` subdomain template).

## Credits / license

This repo is derived from the CloudRF Signal Server project (forked from SPLAT!, which was deleted upstream; see the original upstream notes in git history / the prior README). See [LICENSE.txt](LICENSE.txt) for the GPLv2 license. Not affiliated with or endorsed by SMRA or any repeater owner. Signal Server is an open-source RF propagation simulator; output accuracy depends on input DEM/clutter quality. See the REDO guide for exact reproduction steps.
