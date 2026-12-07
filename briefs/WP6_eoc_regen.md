# Worker 6 — Regenerate EOC projection (owns SMRA_Repeaters/EOC.tif + QGIS_scripts/build_qgis.py + docs)

Repo root: /home/rick/data/research/Signal-Server (cd first)

Context: The legacy EOC raster (smraEOC.tif, older in-year, 60 ft antenna) is being replaced.
New spec: location 40.212942, -77.159674 | frequency 146 MHz | ERP 50 W | antenna 100 ft | rx height 6 ft
(rxh 6 ft to match the 5 SMRA repeater projections this session; do NOT use 15 ft).

Steps (strict order):
1. Run: ./run_signal.sh -lat 40.212942 -lon -77.159674 -f 146 -erp 50 -txh 100 -rxh 6 -o SMRA_Repeaters/EOC
2. Verify the run ended "=== Complete ===", ./SMRA_Repeaters/EOC.tif exists and is valid:
   - gdalinfo SMRA_Repeaters/EOC.tif (size, CRS) + QgsRasterLayer valid
3. Update QGIS_scripts/build_qgis.py:
   - EOC_TIF = REPO / "SMRA_Repeaters" / "EOC.tif"
   - Update the script docstring layer-list comment line mentioning the old coverageMaps path
4. Update docs:
   - README.md: any "90 - EOC" / EOC path row; mention EOC is 146 MHz / 100 ft / 50 W (rx 6 ft)
   - docs/REDO_INSTRUCTIONS.md: EOC row + any "external/not regenerated" note — now it is generated
   - SMRA_Repeaters/README.md if it references coverageMaps/smraEOC.tif (update path)
5. Scratch legacy EOC artifacts (these 7 files, NOTHING else):
   coverageMaps/smraEOC.tif
   coverageMaps/smraEOC.ppm
   coverageMaps/smraEOC.tif.aux.xml
   coverageMaps/smraEOC_CalTopo.tif
   coverageMaps/smraEOC_CalTopoT.tif
   coverageMaps/qgisExport_smraEoc.tif
   coverageMaps/qgisExport_smraEoc.tif.aux.xml
   Do NOT touch any other files in coverageMaps/ (keep kc3dru_*, qgisExport_myVhf.tif, etc.)
6. Rebuild the qgz: QT_QPA_PLATFORM=offscreen python3 QGIS_scripts/build_qgis.py
   - Confirm the reload prints the EOC layer with crs=EPSG:4326, opacity 0.50, visible=False (hidden on open, only flagship 143 visible)
7. Report: file sizes + timestamps of EOC.tif, reload verification line for EOC layer, deletion confirmations of the 7 legacy files

Constraints: no git. Do NOT modify any other rasters or data files. Finish with literal line WP6-DONE.
