# Worker 4 — SMRA QGIS project fixes (owns SMRA_Repeaters.qgz, SMRA_Repeaters/*.gpkg, QGIS_scripts/build_qgis.py, SMRA_Repeaters/preview.png)

Repo root: /home/rick/data/research/Signal-Server (cd first)
The project SMRA_Repeaters.qgz and build script QGIS_scripts/build_qgis.py were created previously.
Apply these fixes in QGIS_scripts/build_qgis.py, then RE-RUN it to rebuild the project and re-render the preview.

Fix 1 — remove the "performing transformations" dialog on open:
  * County layer: re-save SMRA_Repeaters/county_lines.gpkg in EPSG:3857 (e.g. ogr2ogr -f GPKG -t_srs EPSG:3857 out.gpkg in.gpkg).
  * Repeater sites: rebuild repeater_sites.gpkg in EPSG:3857 (convert the 3 points from EPSG:4326 to EPSG:3857).
  * Rasters (5 repeater tifs + EOC) stay EPSG:4326 — leave alone; QGIS handles those.
  * Note in code comments why vector layers must be project CRS (3857).

Fix 2 — initial view zooms to the County Lines layer on open:
  * After building, set the project's default view extent to the county-lines extent using
    project.viewSettings().setDefaultViewExtent(county_extent) then project.viewSettings().setUseProjectScales(False) perhaps; 
    verify the property persists by re-reading the project and printing defaultViewExtent().
  * Also consider setting defaultRotation=0. Verify with a reload.

Fix 3 — raster transparency:
  * Opacity 0.5 on ALL projection rasters: the 5 repeater rasters AND EOC.

Fix 4 — basemap:
  * REPLACE the OpenTopoMap XYZ basemap layer with a GRAYSCALE hillshade basemap:
    url: https://server.arcgis.com/ArcGIS/rest/services/World_Hillshade/MapServer/tile/{z}/{y}/{x}
    Use QgsRasterLayer with "type=xyz&url=<above>" and name "98 - Gray Basemap".
    Keep opacity modest (0.6-0.9).
  * Do NOT use the {s} subdomain (QGIS XYZ does not support it).

Fix 5 — distinct antenna-site marker + standout labels:
  * Marker: make the points visually distinct — e.g. filled star or triangle, larger (4-5mm), dark stroke, something like orange/red fill + white stroke so it pops on the gray basemap.
  * Labels: keep Sans Serif 12pt but bump to weight 75 (bold-ish), WHITE background buffer 1.2mm (or stronger: enabled buffer with bigger size) so the text stands out from the background. Verify the buffer is actually enabled in the label settings (QgsTextBufferSettings).

Verification (must print):
  * After rebuild, reload the project and print: layer names + type + opacity + visible state (in legend order), the county extent stored as default view extent, the raster opacities, and whether the vector layers report crs=EPSG:3857.
  * Confirm preview.png is re-rendered (timestamp check).

Constraints: do NOT use git. Do NOT modify SMRA_Repeaters/*.tif or other data files. Do NOT delete the old county gpkg file until the new one is written; keep names identical (county_lines.gpkg, repeater_sites.gpkg, preview.png, SMRA_Repeaters.qgz, QGIS_scripts/build_qgis.py). Finish with the literal line WP4-DONE.
