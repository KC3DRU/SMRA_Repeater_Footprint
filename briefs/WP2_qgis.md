# Worker 2 — SMRA QGIS project (owns only SMRA_Repeaters.qgz build + QGIS_scripts/)

Repo root: /home/rick/data/research/Signal-Server (cd there first)
Lead will report when the 5 projection GeoTIFFs exist in SMRA_Repeaters/.

Context (do NOT re-derive; use these):
- Base map: OpenTopoMap XYZ, url https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png (subdomains a,b,c,d; include hillshade info in README)
- County boundaries: extract from /home/rick/data/research/smraMap/data/boundaries.gpkg (layer pa_counties, GEOID IN ('42001','42041','42043','42055','42067','42071','42099','42133')) into ./SMRA_Repeaters/county_lines.gpkg (small). Do NOT copy mcd/zcta layers into the project.
- County label style: Sans Serif 17pt, weight 75 (bold-ish), color 26,26,26, no halo needed besides white buffer
- Repeater-site labels: Sans Serif 12pt, weight 50, color 26,26,26 (this is the township label font info from the prior project)
- Repeater sites (points, one per named repeater):
  Lambs Gap: 40.30553, -77.006999
  3 Squares Hollow: 40.2215091, -77.5326261
  South Mtn: 40.078253, -77.223957
- EOC raster: /home/rick/data/research/Signal-Server/coverageMaps/smraEOC.tif — label as "EOC"
- The 5 new GeoTIFFs: SMRA_Repeaters/LambsGap_440.tif, 3SquaresHollow_146.tif, 3SquaresHollow_440.tif, SouthMtn_143.tif, SouthMtn_440.tif — each a SEPARATE layer, individually toggleable
- QGIS python is importable (qgis module). Use PyQGIS in a script, not the GUI.
- Do NOT use git. Do NOT touch SMRA_Repeaters/*.tif files or anything outside SMRA_Repeaters/ + SMRA_Repeaters.qgz + QGIS_scripts/.

Phase A (do now):
1. Extract the 8-county boundary layer to SMRA_Repeaters/county_lines.gpkg (use ogr2ogr: `ogr2ogr -f GPKG SMRA_Repeaters/county_lines.gpkg /home/rick/data/research/smraMap/data/boundaries.gpkg -where "GEOID IN ('42001','42041','42043','42055','42067','42071','42099','42133')" -select_layer pa_counties` — check that a filtered copy doesn't break; if -where filtering is awkward, copy the whole gpkg once into SMRA_Repeaters/county_lines.gpkg and add a subset expression on the layer instead, then delete nothing)
2. Write QGIS_scripts/build_qgis.py implementing the full project build (basemap, county lines with 17pt labels, 5 rasters, EOC raster, repeater points with 12pt labels, project CRS 3857 to match prior project, neat layer panel naming). Use the prior project's settings for raster transparency where sensible.

Phase B (wait for the 5 tifs to exist, then run):
3. `python3 QGIS_scripts/build_qgis.py` — build SMRA_Repeaters.qgz. Verify: open the .qgz with PyQGIS, print every layer name + visibility, confirm all 5 tifs + EOC are present, and render a preview PNG of the project (qgis CLI or PyQGIS map render) to SMRA_Repeaters/preview.png.

Done criteria: SMRA_Repeaters.qgz exists and loads with all 9-10 layers (basemap + county lines + 5 repeater rasters + EOC + repeater points), plus SMRA_Repeaters/preview.png exists. Then print the literal line WP2-DONE and stop.
