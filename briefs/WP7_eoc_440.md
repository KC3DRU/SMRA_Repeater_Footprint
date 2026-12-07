# Worker 7 — Add EOC 440 MHz projection (owns SMRA_Repeaters/EOC_440.tif + QGIS_scripts/build_qgis.py + docs)

Repo root: /home/rick/data/research/Signal-Server (cd first)

Context: the EOC 146 MHz layer (SMRA_Repeaters/EOC.tif, 90 - EOC, opacity 0.5, hidden on open) was just regenerated.
Now add a 440 MHz version of the same site:
  location 40.212942, -77.159674 | 146 MHz -> 440 MHz | ERP 50 W | antenna 100 ft | rx 6 ft

Steps (strict order):
1. Run: ./run_signal.sh -lat 40.212942 -lon -77.159674 -f 440 -erp 50 -txh 100 -rxh 6 -o SMRA_Repeaters/EOC_440
2. Verify "=== Complete ===", then gdalinfo SMRA_Repeaters/EOC_440.tif (valid, EPSG:4326) + QgsRasterLayer valid.
3. Update QGIS_scripts/build_qgis.py:
   - Add EOC_440_TIF = REPO / "SMRA_Repeaters" / "EOC_440.tif"
   - Add layer "91 - EOC 440" after "90 - EOC" (opacity 0.5, hidden on open — same visibility rule: only
     basemap + sites + county + South Mtn 143 visible). Keep "90 - EOC" visible=False (hidden).
   - Update the docstring layer-list comment accordingly.
   - Update quick sanity check that all layers render (nothing new visible on open).
4. Update docs (README.md + docs/REDO_INSTRUCTIONS.md) with the new 440 EOC layer row/command
   (keep the 146 MHz row). Keep it concise.
5. Rebuild: QT_QPA_PLATFORM=offscreen python3 QGIS_scripts/build_qgis.py
   - Reload verification: both EOC layers present, crs EPSG:4326, opacity 0.50, visible=False;
     143 still visible; basemap/sites/county visible.
6. Report: EOC_440.tif size/timestamp, reload verification lines for both EOC layers, file size change in preview.

Constraints: no git. Do NOT modify any other rasters/data files. Finish with literal line WP7-DONE.
