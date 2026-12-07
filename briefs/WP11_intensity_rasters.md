# Worker 11 — Intensity rasters: stepped single-hue palettes re-driven by decoded signal level

Repo root: /home/rick/data/research/Signal-Server (cd first)

Background
==========
The rasters in SMRA_Repeaters/ are RGB images painted by signalserver from the 16-entry .dcf
palette (red=strongest ... pink=weakest). The user manually applied a "stepped palette" on the
two 2-meter layers, but drove the ramp off the GREEN channel, which is not monotonic in the
signal. It inverts the map: strongest (red) => green=0 => pale; weakest (pink) => green=194 => dark.

The fix (do this exactly): decode the underlying signal from each raster (nearest palette color in
the sibling .dcf), produce a single-band Float32 "intensity" GeoTIFF (0 = weakest .. 1 = strongest,
white background = no coverage => nodata), and drive the raster layer's stepped paletted renderer
off that single band. Palette colors stay stepped (12 classes) and single-hue per site:
- Lambs Gap 443  -> BLUE  (was Lambs Gap 440) ; files LambsGap_440.tif
- 3 Squares Hollow 146 (2m) -> ORANGE (site Hue) ; 3 Squares Hollow 444 -> same orange ; files 3SquaresHollow_146.tif / 3SquaresHollow_440.tif
- South Mtn 143 (2m, flagship) -> RED  ; South Mtn 440 -> same red ; files SouthMtn_143.tif / SouthMtn_440.tif
- EOC + EOC 440  -> PURPLE ; files EOC.tif / EOC_440.tif

Full specs below. Do not ask questions; proceed to finish with literal WP11-DONE. No git/commit.

## 1) New script QGIS_scripts/build_intensity_rasters.py
- For each of the 7 tifs above (stem = name without .tif), produce SMRA_Repeaters/<stem>_intensity.tif
  - Load source with PIL -> uint8 (H,W,3)
  - Read sibling .dcf (same stem) -> list of (dBm, r, g, b); tolerate hex-color text? Default .dcf format is "+0: 255,   0,   0" (note optional "+" sign & whitespace) -> regex: r'([+-]?\d+):\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)'
  - Decode each pixel: distance^2 to the 16 palette colors -> nearest -> dBm level
  - White pixels (exactly 255,255,255) -> nodata (intensity = -9999)
  - intensity = clip((dBm + 150) / 150.0, 0.0, 1.0)  # -150 dBm -> 0, 0 dBm -> 1
  - Write single-band Float32 GTiff, same geotransform + EPSG:4326 projection as source, nodata = -9999
  - Use osgeo.gdal for I/O (gdal GDAL 3.8 known). Use PIL for reading source. Use numpy.
  - Chunk pixels (e.g. 2M) to bound memory.
  - Skip if intensity tif exists AND is newer than the source tif (print "up to date").
  - Print per-file row count + sha of file path.

## 2) Modify QGIS_scripts/build_qgis.py
- Keep the existing layer order / visibility / basemap / sites / county lines / default view extent.
- RASTERS list: point each layer at its intensity tif instead:
    ("Lambs Gap 443",        "LambsGap_440_intensity.tif"),
    ("3 Squares Hollow 146", "3SquaresHollow_146_intensity.tif"),
    ("3 Squares Hollow 444", "3SquaresHollow_440_intensity.tif"),
    ("South Mtn 143",        "SouthMtn_143_intensity.tif"),
    ("South Mtn 440",        "SouthMtn_440_intensity.tif"),
  EOC_TIF = ... EOC_intensity.tif ; EOC_440_TIF = ... EOC_440_intensity.tif ; docstring updated.
- Add per-site palette dict and apply_ramp(layer, pale, dark, 12):
    vals = [i/(n-1) for i in range(n)]            # 12 evenly-spaced classes 0.0..1.0
    colors = linear-interpolate(pale, dark, t)     # t = i/(n-1); dark at high intensity
    classes = [QgsPalettedRasterRenderer.Class(v, QColor(c), f"{v:.2f}") for v, c in zip(vals, colors)]
    renderer = QgsPalettedRasterRenderer(layer, 1, classes)
    layer.setRenderer(renderer)
  Palette endpoints:
    blue:   pale #eaf3ff -> dark #0a3a8c       (Lambs Gap 443)
    orange: pale #fff2e3 -> dark #d64e00       (3 Squares Hollow 146 / 444)
    red:    pale #ffe5e1 -> dark #b81919       (South Mtn 143 / 440)
    purple: pale #f2e9fb -> dark #5f2a86       (EOC 146 / 440)
  Apply with n=12 classes per raster.
- Keep opacity 0.5 per raster layer.
- The basemap (98 - Gray Basemap) must stay: OpenTopoMap XYZ + saturation=-100 frame + opacity 0.33.
- The sites/county layers do not change.
- Re-run the rebuild: QT_QPA_PLATFORM=offscreen python3 QGIS_scripts/build_qgis.py

## 3) Docs (README.md, docs/REDO_INSTRUCTIONS.md, SMRA_Repeaters/README.md if present)
- Architecture/layer table: raster layers are intensity GeoTIFFs rendered by stepped paletted
  renderer, single hue per site, dark=strong/pale=weak, 12 classes.
- Per-site hue mapping: Lambs Gap=blue, 3 Squares Hollow=orange, South Mtn=red, EOC=purple.
- New file mention: QGIS_scripts/build_intensity_rasters.py + <stem>_intensity.tif in SMRA_Repeaters/.
- Update file tables (intensity tifs are derived & gitignored).
- Update the "how the layers render" section.

## 4) Verification (print output)
- Fresh QgsProject reload of SMRA_Repeaters.qgz:
    - Rasters: QgsPalettedRasterRenderer, band=1, 12 classes each
    - dark class color present and pale class color present (spot-check a few)
    - wrong-channel renderer gone (QgsMultiBandColorRenderer/green-band palettes NOT used)
    - visibility flags unchanged (143 + Gray Basemap + Repeater Sites + County Lines visible; the rest hidden but toggleable)
    - basemap still 0.33 opacity + saturation filter on
- Preview re-renders (fresh mtime).
- Sample 3-4 pixels from preview.png: corners of visible layers + a center pixel. Report colors + values.
  (You can't view the image; just report the RGB values of a few sampled pixels.)
- Intensity tifs: 7 files exist, each single-band float32, nodata=-9999, dims match source.

Finish with literal line WP11-DONE. No git. No commit.
