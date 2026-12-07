# Worker 8 — OpenTopoMap gray basemap (owns SMRA_Repeaters.qgz + QGIS_scripts/build_qgis.py + docs)

Repo root: /home/rick/data/research/Signal-Server (cd first)

Background: The current basemap ("98 - Gray Basemap") uses CartoDB Positron tiles.
The user wants the basemap to be OpenTopoMap (https://a.tile.opentopomap.org/{z}/{x}/{y}.png),
rendered GRAYSCALE — exactly the technique visible in the prior project's
"98 - Open Street Map" layer: a raster hueSaturation filter set to saturation=-100, on=True.

Steps (strict order) in QGIS_scripts/build_qgis.py:
1. Change the Basemap URL to the OpenTopoMap XYZ endpoint above (same xyz pattern, no {s} subdomain — keep "a").
2. After the QgsRasterLayer is created and before adding to the project, apply the grayscale filter:
   from qgis.core import QgsHueSaturationFilter
   hf = basemap.hueSaturationFilter(); hf.setSaturation(-100); hf.setOn(True)
   (Also consider hf.setInvertColors(False) defensively.) Keep the existing opacity (0.8) and name "98 - Gray Basemap".
3. Docstring: update the basemap line to OpenTopoMap + raster huesaturation filter effect.
4. Update docs/README/REDO: replace all CartoDB Positron mentions with OpenTopoMap (URL + grayscale effect)
   Keep names consistent ("98 - Gray Basemap", OpenTopoMap tiles, grayscale).
5. Rebuild: QT_QPA_PLATFORM=offscreen python3 QGIS_scripts/build_qgis.py
6. Verify from a fresh reload of the qgz:
   - Layer named "98 - Gray Basemap": source contains a.tile.opentopomap.org
   - hueSaturationFilter() returns saturation == -100, on == True
   - opacity == 0.8, visible == True
   - Layer tree + visibility unchanged otherwise (only flagship 143 visible; sites/county/basemap visible)
7. Report the verification output.

Constraints: no git. Do NOT modify any .tif/.ppm/.dcf or data files. Do NOT touch radio-tower.svg, the sites layer, or the rasters. Finish with literal line WP8-DONE.
