# SMRA Repeaters — Redo Instructions

Step-by-step guide to reproduce everything in this repo (5 coverage GeoTIFFs + QGIS project).
All commands are run from the repo root: `cd /home/rick/data/research/Signal-Server`

## Prerequisites

- **Repo** — `/home/rick/data/research/Signal-Server` (cd into it first).
- **signalserver binary** — `src/build/signalserver` (built from this repo).
  If missing, rebuild:
  ```bash
  cd src
  mkdir -p build && cd build
  cmake ..
  make -j
  cd ../..
  ```
  Requirements: C++14 compiler, CMake >= 3.5, pthread/bz2/dl/z.
- **DEM tiles** — `demFiles/` (~9 GB GeoTIFF/SDF set, do NOT delete). `run_signal.sh` defaults to `-sdf ./demFiles`.
- **Wrapper script** — `./run_signal.sh` (runs signalserver, then converts the `.ppm` output to a GeoTIFF with `gdal_translate`, EPSG:4326).
- **Python** — `python3` with PyQGIS (`qgis` module) for the QGIS build.
- **Network** — needed to fetch OpenTopoMap tiles when opening/rendering the project in QGIS.

## The 5 projections (copy-paste, one line per projection)

Common flags: `-erp 100 -rxh 6 -o SMRA_Repeaters/<BASE>` (ERP 100 W, rx height 6 ft, resolution 3600 m).
`run_signal.sh` produces `<BASE>.ppm` then converts it to `<BASE>.tif` (EPSG:4326).

```bash
./run_signal.sh -lat 40.30553   -lon -77.006999  -f 440 -txh 140 -erp 100 -rxh 6 -o SMRA_Repeaters/LambsGap_440
./run_signal.sh -lat 40.2215091 -lon -77.5326261 -f 146 -txh 100 -erp 100 -rxh 6 -o SMRA_Repeaters/3SquaresHollow_146
./run_signal.sh -lat 40.2215091 -lon -77.5326261 -f 440 -txh 100 -erp 100 -rxh 6 -o SMRA_Repeaters/3SquaresHollow_440
./run_signal.sh -lat 40.078253  -lon -77.223957  -f 143 -txh 126 -erp 100 -rxh 6 -o SMRA_Repeaters/SouthMtn_143
./run_signal.sh -lat 40.078253  -lon -77.223957  -f 440 -txh 126 -erp 100 -rxh 6 -o SMRA_Repeaters/SouthMtn_440
```

| Site             | Lat      | Lon       | Freq (MHz) | txh (ft) | BASE            |
|------------------|----------|-----------|------------|----------|-----------------|
| Lambs Gap        | 40.30553 | -77.006999 | 440       | 140      | LambsGap_440    |
| 3 Squares Hollow | 40.2215091 | -77.5326261 | 146    | 100      | 3SquaresHollow_146 |
| 3 Squares Hollow | 40.2215091 | -77.5326261 | 440    | 100      | 3SquaresHollow_440 |
| South Mtn        | 40.078253 | -77.223957 | 143   | 126      | SouthMtn_143    |
| South Mtn        | 40.078253 | -77.223957 | 440   | 126      | SouthMtn_440    |

Output: `SMRA_Repeaters/<BASE>.tif` (+ `.ppm`, `.dcf`, `.tif.aux.xml`), each ~86 MB.
(Intensity rasters are then derived by the builder step below; they do not overwrite the source `.tif`s.)

Notes:
- ERP is in **watts** (signalserver expects W, not dBW). 100 W ERP.
- Rx height **6 ft** (`-rxh 6`); txh is tower height in feet.
- Resolution is **3600 m** (`-res 3600`, the default of run_signal.sh).
- `-o` must be a relative base name; the wrapper passes it straight through.

## EOC reference rasters (generated)

EOC site — 40.212942, -77.159674, ERP 50 W, antenna 100 ft, rx 6 ft:

```bash
# 146 MHz
./run_signal.sh -lat 40.212942 -lon -77.159674 -f 146 -erp 50 -txh 100 -rxh 6 -o SMRA_Repeaters/EOC
# 440 MHz
./run_signal.sh -lat 40.212942 -lon -77.159674 -f 440 -erp 50 -txh 100 -rxh 6 -o SMRA_Repeaters/EOC_440
```

Outputs: `SMRA_Repeaters/EOC.tif` and `SMRA_Repeaters/EOC_440.tif` (+ siblings). The project
references them as the `90 - EOC` / `91 - EOC 440` reference rasters (WGS84, 50% opacity,
hidden on open) and does NOT overwrite them.

## Class-index intensity rasters

```bash
python3 QGIS_scripts/build_intensity_rasters.py
```

Reads each projection + EOC `.tif` (+ its sibling `.dcf` palette), decodes each pixel's signal level
(nearest palette color), quantizes to 4 integer classes (0 = weakest "(-110) - (-90)", 3 = strongest "(-20) - (0)"; 255 = no coverage),
and writes `SMRA_Repeaters/<stem>_intensity.tif` (uint8, same geotransform + EPSG:4326).
Pixels decoded below -110 dBm are cleared to 255 (no ham coverage). Each class groups 3 of the original
10 dB bands (one class per 30 dB): -110 -> 0, -100 -> 0, -90 -> 0, -80 -> 1, ..., 0 -> 3.
Skipped if the intensity tif is already newer than its source.

## QGIS project build

```bash
QT_QPA_PLATFORM=offscreen python3 QGIS_scripts/build_qgis.py
```

(the script sets the offscreen platform itself but exporting it does no harm).
Requires: the 7 intensity GeoTIFFs in `SMRA_Repeaters/` (built above), the county gpkg (see below), and
network access for OpenTopoMap tiles.
Outputs: `SMRA_Repeaters.qgz` and `SMRA_Repeaters/preview.png`.

## Opening / what's in the project

Open `SMRA_Repeaters.qgz` in QGIS. Layers (bottom → top):

| Layer | What it is |
|-------|-----------|
| 98 - Gray Basemap | OpenTopoMap light-gray XYZ tiles (`https://a.tile.opentopomap.org/{z}/{x}/{y}.png`), saturation=-100 grayscale filter, 20% opacity |
| 91 - EOC 440 | `SMRA_Repeaters/EOC_440_intensity.tif` — purple ramp, 4 classes (middle color of 3-band grouping), 50% opacity |
| 90 - EOC | `SMRA_Repeaters/EOC_intensity.tif` — purple ramp, 4 classes (middle color of 3-band grouping), 50% opacity |
| 80 - Lambs Gap 443 | `SMRA_Repeaters/LambsGap_440_intensity.tif` — blue ramp, 4 classes (middle color of 3-band grouping), 50% opacity |
| 80 - 3 Squares Hollow 146 | `SMRA_Repeaters/3SquaresHollow_146_intensity.tif` — orange ramp, 4 classes (middle color of 3-band grouping), 50% opacity |
| 80 - 3 Squares Hollow 444 | `SMRA_Repeaters/3SquaresHollow_440_intensity.tif` — orange ramp, 4 classes (middle color of 3-band grouping), 50% opacity |
| 80 - South Mtn 143 | `SMRA_Repeaters/SouthMtn_143_intensity.tif` — red ramp (flagship), 4 classes (middle color of 3-band grouping), 50% opacity |
| 80 - South Mtn 440 | `SMRA_Repeaters/SouthMtn_440_intensity.tif` — red ramp, 4 classes (middle color of 3-band grouping), 50% opacity |
| 70 - County Lines | `SMRA_Repeaters/county_lines.gpkg` — 8 PA counties, outline-only, Sans Serif 17pt bold labels |
| 60 - Repeater Sites | `SMRA_Repeaters/repeater_sites.gpkg` — 3 points (Lambs Gap, 3 Squares Hollow, South Mtn), Sans Serif 12pt labels |

Project CRS: EPSG:3857. Repeater rasters are individually toggleable. On open only the flagship South Mtn 143 projection plus the base map, repeater sites and county lines are visible; all other layers are hidden but toggleable. Rasters render as single-hue stepped ramps (4 classes, each covering a 10-dB x 3 = 30 dB band: pale → dark = weak → strong; 50% opacity).
Each class legend label reads "Layer N, (A) - (B)" over its band (e.g. "Layer 0, (-110) - (-90)"); every layer starts collapsed in the legend — expand one to see the cuts.
Hue mapping: Lambs Gap = blue, 3 Squares Hollow = orange, South Mtn = red, EOC = purple. Repeater labels: Sans Serif 12pt, weight 75, RED text (#ff0000) with a 1.2 mm white halo; county labels: Sans Serif 17pt, weight 75, 1.2 mm white halo; repeater markers: radio-tower SVG (10 mm, dark-red fill + white stroke).

## County gpkg provenance

Source: `/home/rick/data/research/smraMap/data/boundaries.gpkg`, layer `pa_counties`.
GEOID subset: `42001`, `42041`, `42043`, `42055`, `42067`, `42071`, `42099`, `42133`
(Adams, Cumberland, Franklin, Dauphin, Juniata, Lancaster, Perry, York).

Re-extract (from repo root):

```bash
ogr2ogr -f GPKG SMRA_Repeaters/county_lines.gpkg \
  /home/rick/data/research/smraMap/data/boundaries.gpkg -where \
  "GEOID IN ('42001','42041','42043','42055','42067','42071','42099','42133')" \
  -select_layer pa_counties
```

## Notes

- Do not delete `demFiles/` (9 GB) — signalserver needs it for every projection.
- Do not delete the `.ppm`/`.dcf`/`.tif.aux.xml` files next to the GeoTIFFs if you want to byte-reproduce the set; only the `.tif` matters for QGIS.
