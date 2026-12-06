# SMRA Repeaters — Working Log

Request (2026-12-02): generate Signal Server propagation predictions for
Lambs Gap (440 MHz, 140 ft), 3 Squares Hollow (146 MHz, 100 ft),
South Mtn (143 MHz, 126 ft); plus 440 MHz projections for 3 Squares Hollow
and South Mtn (5 total). ERP 100 W, rx height 6 ft. Output in SMRA_Repeaters/.
Then build QGIS project (Open Topo basemap, county boundaries from smra_coverage.qgz,
EOC layer, repeater labels with township font info, county labels with county font size).
Also: redo instructions doc + README + local commits.

## Coordinates (from Google Maps links)
- Lambs Gap:  40.30553, -77.006999  (40°18'19.9"N 77°00'25.2"W)
- 3 Squares Hollow: 40.2215091, -77.5326261
- South Mtn:  40.078253, -77.223957

## Environment
- Signal Server: this repo (/home/rick/data/research/Signal-Server), run via ./run_signal.sh
  (signalserver binary: src/build/signalserver; DEM dir demFiles; resolution 3600 m default;
  100 W ERP => -erp 100; dbm mode default)
- Base map: OpenTopoMap xyz (https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png) — includes hillshade
- County boundaries: /home/rick/data/research/smraMap/data/boundaries.gpkg (layer pa_counties, GEOID IN 42001,42041,42043,42055,42067,42071,42099,42133)
- County label font (from smra_coverage.qgs): Sans Serif 17pt, weight 75, color 26,26,26
- Township label font (from smra_coverage.qgs): Sans Serif 12pt, weight 50, color 26,26,26
- EOC projection: coverageMaps/smraEOC.tif (6136x4689, EPSG:4326, -78.011..-76.307, 39.562..40.864)
- EOC: smraEOC projection (done previously) — labeled "EOC"

## Tasks
- [ ] 0. Local commit of starting state
- [ ] 1. Resolve site coordinates (done — see above)
- [ ] 2. Run 5 projections via run_signal.sh (workers)
- [ ] 3. Build QGIS project SMRA_Repeaters.qgz (county lines, OpenTopo basemap, 5 raster layers, EOC, repeater site labels)
- [ ] 4. Redo instructions + README
- [ ] 5. Local commits per milestone
- [ ] 6. Final report

## Decisions (lead)
(to be filled)
