# Worker 12 — Intensity rasters via LUT (replaces the slow nearest-color-distance version)

Repo root: /home/rick/data/research/Signal-Server (cd first)

Background: briefs/WP11's approach (nearest-palette-color distance per pixel, chunked) is far too slow —
20+ minutes and still only 2 of 7 files written. Kill it and do this instead.

First:
- Delete the 2 partial files SMRA_Repeaters/3SquaresHollow_146_intensity.tif and SMRA_Repeaters/LambsGap_440_intensity.tif
  (they may have been written in a broken state). Keep source .tif/.dcf.
- Rewrite QGIS_scripts/build_intensity_rasters.py with the fast LUT approach:
    1) Read each tif via PIL -> np.array (H,W,3) uint8
    2) Build packed 32-bit pixel ids: p = r*65536 + g*256 + b
    3) uniq, inv = np.unique(p.flatten(), return_inverse=True)  # ~16-17 distinct values
    4) For each unique value, map to intensity:
       - white (255,255,255) -> -9999 (nodata)
       - otherwise -> nearest palette entry (dBm + rgb) from the sibling .dcf (use simple RGB distance; N=16)
         -> intensity = clip((dBm + 150) / 150.0, 0.0, 1.0)
    5) intensity = lut[inv].reshape((H, W)).astype(np.float32)
    6) Write via osgeo.gdal: single-band Float32 GTiff, same geotransform + EPSG:4326 projection as source,
       TILED=YES, BLOCKXSIZE=256, BLOCKYSIZE=256, nodata = -9999, use band.WriteArray(intensity) ONCE (no row chunk loop)
    7) Print per file: rows x cols + sha256[:16]
- Re-run the script (expect < 1 minute total) — confirm all 7 files exist.

Then, still in this brief run:
- Apply the paletted-renderer changes to QGIS_scripts/build_qgis.py (see the WP11 brief for exact spec;
  keep: 12 classes, dark=strong, palette endpoints, opacity 0.5, visibility flags, basemap, default view,
  preview re-render, docstring updates). Raster sources must point at <stem>_intensity.tif.
  Palette endpoints (same as WP11): Lambs Gap=BLUE(#eaf3ff -> #0a3a8c), 3 Squares Hollow=ORANGE(#fff2e3 -> #d64e00),
  South Mtn=RED(#ffe5e1 -> #b81919), EOC 146+440=PURPLE(#f2e9fb -> #5f2a86).
- Rebuild: QT_QPA_PLATFORM=offscreen python3 QGIS_scripts/build_qgis.py
- Verify (fresh QgsProject reload):
    * 7 raster layers: QgsPalettedRasterRenderer, band=1, 12 classes each, dtypes sane
    * spots: a dark class color present AND a pale class color present
    * visibility flags unchanged (143 + Gray Basemap + Repeater Sites + County Lines visible; others hidden but toggleable)
    * basemap still 0.33 opacity + saturation filter on
- Preview re-renders (check mtime).
- Pixel-sample 3-4 pixels from the fresh preview.png; report RGB values + which layer/region.
- Docs: README.md + docs/REDO_INSTRUCTIONS.md + SMRA_Repeaters/README.md — update architecture + layer table:
  rasters are intensity GeoTIFFs rendered by stepped paletted renderer, single-hue-per-site (blue/orange/red/purple),
  dark=strong/pale=weak, 12 classes. Note intensity .tifs are derived+gitignored. Mention build_intensity_rasters.py.
- Finish with literal line WP12-DONE.

No git. No commit.
