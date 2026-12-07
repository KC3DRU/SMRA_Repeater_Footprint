# Worker 9 — opacity 33% + towers 10mm (owns SMRA_Repeaters.qgz + QGIS_scripts/build_qgis.py + docs)

Repo root: /home/rick/data/research/Signal-Server (cd first)

Make exactly two changes in QGIS_scripts/build_qgis.py:
1. 98 - Gray Basemap: change setOpacity(0.8) → setOpacity(0.33) (grayscale basemap at 33% opacity).
2. Repeater marker: change marker.setSize(5.0) → marker.setSize(10.0) (radio towers at 10mm).

Then:
3. Update docstring line 7-8 basemap opacity mention and the tower/marker mention (if present in the docstring) to match (33% / 10mm).
4. Update README.md and docs/REDO_INSTRUCTIONS.md bullets that mention "80% opacity" for the basemap and "5 mm" / "4.5 mm" tower marker to match (33% / 10 mm).
5. Rebuild: QT_QPA_PLATFORM=offscreen python3 QGIS_scripts/build_qgis.py
6. Verify from a fresh QgsProject reload:
   - 98 - Gray Basemap: opacity ≈ 0.33
   - 60 - Repeater Sites: QgsSvgMarkerSymbolLayer size == 10.0 (mm)
   - visibility flags + filter saturation=-100 unchanged (South Mtn 143 flagship visible, others hidden but toggleable)
   - preview.png re-rendered (timestamp newer than the reload run)
7. Print the verification output.

Constraints: no git/commit. Do NOT touch .tif/.ppm/.dcf/.svg sources. Finish with literal line WP9-DONE.
