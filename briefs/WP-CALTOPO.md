# WP-CALTOPO — CalTopo export files for the SMRA repeater project

You are the only writer for these paths — do NOT touch anything else.

## Objective
Build `QGIS_scripts/export_caltopo.py` (new file, tracked) that produces,
in the new directory `CalTopo_exports/` (gitignored):

1. **7 color RGBA GeoTIFFs** — one per site x frequency combination — each
   holding a faithful stepped color ramp of the coverage raster, with full
   transparency for nodata, so they auto-align in CalTopo.
2. **1 GeoJSON** — repeater/tower site markers with names (and site metadata
   in properties).

After the build, a QA pass must print and pass for every file.

Do NOT run `git add` or `git commit`. Work only in the working tree.

## Source rasters (read-only, do NOT modify)
`SMRA_Repeaters/<stem>_intensity.tif` — single-band uint8 GeoTIFFs,
EPSG:4326, TILED, nodata 255. Each class index 0..3 = that class's stepped
color (class 3 = strongest), 255 = no-coverage / nodata.

| label (CalTopo name suffix) | file | site |
|---|---|---|
| Lambs Gap 443 | `LambsGap_440_intensity.tif` | Lambs Gap (440 MHz, label 443 is a display-only name) |
| 3 Squares Hollow 146 | `3SquaresHollow_146_intensity.tif` | 3 Squares Hollow (146 MHz) |
| 3 Squares Hollow 444 | `3SquaresHollow_440_intensity.tif` | 3 Squares Hollow (440 MHz, label 444 display-only) |
| South Mtn 143 | `SouthMtn_143_intensity.tif` | South Mtn (143 MHz) |
| South Mtn 440 | `SouthMtn_440_intensity.tif` | South Mtn (440 MHz) |
| EOC 146 | `EOC_intensity.tif` | EOC 2M Tower (146 MHz) |
| EOC 440 | `EOC_440_intensity.tif` | EOC 2M Tower (440 MHz) |

Output file names: `<stem>_propagation.tif` (see table: `LambsGap_440_propagation.tif`,
`3SquaresHollow_146_propagation.tif`, `3SquaresHollow_440_propagation.tif`,
`SouthMtn_143_propagation.tif`, `SouthMtn_440_propagation.tif`,
`EOC_146_propagation.tif`, `EOC_440_propagation.tif`).

## Class colors (RGBA, EXACT — do not invent other values)
Computed as middle color of each 3-class grouping on the QGIS ramp.
Map class index 0 -> pale[0], 1 -> pale[1], 2 -> pale[2], 3 -> pale[3].
255 (nodata) -> alpha 0 (fully transparent).

| site family | class 0 | class 1 | class 2 | class 3 |
|---|---|---|---|---|
| Lambs Gap (blue) | (214,226,245) | (153,176,213) | (91,126,182) | (30,76,151) |
| 3 Squares Hollow (orange) | (251,227,206) | (240,184,144) | (229,140,83) | (218,88,21) |
| South Mtn (red) | (248,210,206) | (231,161,159) | (214,111,109) | (197,62,61) |
| EOC (purple) | (229,216,240) | (190,166,210) | (152,115,179) | (110,64,148) |

(The QGIS overlay uses the same ramp; colors above are what render in
SMRA_Repeaters.qgz — do not adjust for print/preview.)

## GeoTIFF requirements (critical — a failure here breaks CalTopo auto-alignment)
- Single-band-independent **RGBA** output: bands R,G,B,A (alpha used for nodata only: 255/0 in data -> alpha 255; 255 nodata -> alpha 0).
- Must keep the source raster's CRS exactly: EPSG:4326 with `PROJ6` axis mapping
  `Data axis to CRS axis mapping: 2,1` (this is what the source tifs carry).
- Must keep the source geotransform exactly (origin, pixel size). Build the output
  by cloning the source raster with `osgeo.gdal.Open(...)` and re-writing bands;
  do not recompute geotransform from extent values.
- Compression: `COMPRESS=DEFLATE` + `TILED=YES`, `BLOCKXSIZE=256`, `BLOCKYSIZE=256`.
- Output size must be under 40 MB per file (hard limit for CalTopo map sheets).
- Validate by re-reading the output and asserting:
  1. `raster.RasterXSize == 6136` (or the source width — assert it equals source, do not hardcode)
  2. `raster.RasterYSize == source height`
  3. CRS authid == "EPSG:4326" on the output
  4. geotransform origin + pixel size match the source raster to 12 significant digits
  5. band count == 4
  6. no alpha==0 pixels beyond the source's white/nodata mask (count of alpha==0 in output ==
     count of nodata pixels in source, within rounding)
- Print for each file: sha256, size_mb, nodata %.

## GeoJSON requirements
File: `CalTopo_exports/Repeater_Sites.geojson` — GeoJSON FeatureCollection, WGS84 (EPSG:4326).

4 features, one per site, in this order:

| name (properties.name) | coords | type | freqs | ERP W | txh ft | rxh ft |
|---|---|---|---|---|---|---|
| Lambs Gap | 40.30553, -77.006999 | Repeater | 440 | 100 | 140 | 6 |
| 3 Squares Hollow | 40.2215091, -77.5326261 | Repeater | 146, 440 | 100 | 100 | 6 |
| South Mtn | 40.078253, -77.223957 | Repeater | 143, 440 | 100 | 126 | 6 |
| EOC 2M Tower | 40.212942, -77.159674 | EOC | 146, 440 | 50 | 100 | 6 |

- Each feature: `geometry: {type: "Point", coordinates: [lon, lat]}`
- `properties`: `name` (same as above), `type`, `freqs` (comma-separated string),
  `erp_w` (int), `txh_ft` (int), `rxh_ft` (int), `lat`, `lon` (float, 6 decimals)
- Point order must be `[lon, lat]` — no axis swaps.
- Output file must be valid JSON that parses, and you must `json.load()` it and
  print a check line per feature.

## Output directory
Create `CalTopo_exports/` (gitignored — do not worry about .gitignore yourself).

## Script
- `QGIS_scripts/export_caltopo.py` — shebang `#!/usr/bin/env python3`, executable,
  runnable from repo root as `python3 QGIS_scripts/export_caltopo.py` (or `bash`).
- Reads the 7 intensity tifs + the sites table above; writes 7 RGBA GeoTIFFs + 1 GeoJSON.
- Do NOT add a headless QGIS app (no QgsApplication) — use only `osgeo.gdal` + stdlib.
- Also print a summary block at the end: per-file verification results.
- Keep the output under this shape, e.g.:
  ```
  PY-CALTOPO-DONE
  <sha256 of each file>
  ```
- Do NOT run `git` at all.

## Verification before you report DONE
- Every GeoTIFF passes the draw/verify script (see below) and printed PASS lines.
- The GeoJSON parses; every feature printed.
- `CalTopo_exports/` contains exactly 8 files (7 .tif + 1 .geojson).
- Report with a final line: `PY-CALTOPO-DONE`
