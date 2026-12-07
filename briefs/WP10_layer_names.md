# Worker 10 — Layer name frequency corrections (owns SMRA_Repeaters.qgz + QGIS_scripts/build_qgis.py + docs)

Repo root: /home/rick/data/research/Signal-Server (cd first)

Rename repeater-raster LAYER names (display labels only — do NOT rename data files, and do NOT touch the EOC layers:
"90 - EOC" / "91 - EOC 440" stay as-is since EOC is genuinely 440 MHz):

  "80 - Lambs Gap 440"        -> "80 - Lambs Gap 443"
  "80 - 3 Squares Hollow 440" -> "80 - 3 Squares Hollow 444"
  "80 - South Mtn 440"        -> stays "80 - South Mtn 440" (no change)

Changes to make (only these):
1. QGIS_scripts/build_qgis.py:
   - RASTERS list entries for those two layers
   - docstring line mentioning the 440 names (update accordingly)
   - keep everything else identical (EOC layers, file paths, flagship logic)
2. README.md: every display-name mention of "Lambs Gap 440" -> "Lambs Gap 443" and "3 Squares Hollow 440" -> "3 Squares Hollow 444".
   Do NOT change the EOC layer names, the raster FILE names (LambsGap_440.tif etc.), or the simulation commands.
3. docs/REDO_INSTRUCTIONS.md: same rename treatment for display names.
4. Rebuild: QT_QPA_PLATFORM=offscreen python3 QGIS_scripts/build_qgis.py
   (same default docstring/layer order; preview re-renders)
5. Verify from a fresh reload:
   - the 4 raster layer names: Lambs Gap 443 / 3 Squares Hollow 444 / 3 Squares Hollow 146 / South Mtn 143 / South Mtn 440
   - the two renamed layers' .source() still point at the original files
   - visibility flags unchanged (143 + Gray Basemap + Repeater Sites + County Lines visible; the rest hidden)
   - opacity/filter unchanged (0.5 rasters, 0.33 basemap, saturation -100)
6. Print the verification output.

Constraints: no git/commit. Do NOT touch .tif/.ppm/.dcf/.svg files.
Finish with literal line WP10-DONE.
