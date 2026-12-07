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
- [ ] 6. Final report (pending user review of findings)

## Decisions (lead)
(to be filled)

## Decisions (lead) — 2026-12-02
- ERP semantics: signalserver takes ERP in WATTS (e.g. 100 = 100 W), not dBW. Used -erp 100 for all runs.
- IPPD 3600 default for resolutions matching src/main.cc change; resolution 3600m as run_signal.sh default (-res default 3600).
- Project CRS kept as EPSG:3857 (parity with prior smra_coverage.qgz) — vectors must be converted to 3857 to avoid "performing transformations" dialog. Rasters stay EPSG:4326 (QGIS handles fine).
- Basemap replaced: OpenTopoMap (colored) → Esri World Hillshade (grayscale+hillshade) per user's request for a gray basemap.
- Repeater marker/labels: bigger marker + bolder labels with white buffer so sites stand out.
- EOC layer kept as 90 - EOC (pre-existing raster, NOT regenerated).
- Corrected coverage analysis method: the .tif files are RGB palette images; decode palette to dBm for stats (white = no data, ~24% no-cover for most runs).
- NOT yet decided: exact EOC run parameters (likely ERP 50 W, txh 60 ft, 146 MHz, rxh 15 ft defaults — to confirm from prior session notes).

## Task log
- [x] 0. Local commit 8d18d6f of starting state
- [x] 1. Coordinates resolved
- [x] 2. 5 projections done (LambsGap_440, 3SquaresHollow_146, 3SquaresHollow_440, SouthMtn_143, SouthMtn_440) — all "=== Complete ==="
- [x] 3a. QGIS project built + preview render (Worker 2) — initial state working
- [x] 3b. Reviewer fixes — WP4 done (t3x, WP4-DONE): county gpkg re-saved in 3857; sites re-saved 3857; default view extent = county extent; 0.5 opacity on all 5 projections + EOC; OpenTopoMap replaced with Esri World Hillshade (98 - Gray Basemap, 0.8); star markers + bold labels with 1.2mm buffer; preview.png re-rendered (2000x1595)
- [x] 4. README.md + docs/REDO_INSTRUCTIONS.md drafted (Worker 3)
- [x] 3c. Final reviewer fixes (WP5 done) — CartoDB Positron basemap, red repeater labels, radio-tower marker, county buffer, flagship visibility (143 only visible)
- [x] 5. Final commit(s) — QGIS fixes + EOC regen committed in d3d5b6c (follow-up commit pending)
- [x] 7. EOC regenerated (WP6 done) — new SMRA_Repeaters/EOC.tif (146 MHz, 100 ft, 50 W, rx 6 ft); 7 legacy EOC artifacts scratched; qgz rebuilt
- [x] 8. EOC 440 MHz layer added (WP7 done) — SMRA_Repeaters/EOC_440.tif; layer 91 - EOC 440 (hidden on open); README/REDO/qgz updated
- [ ] 6. Final report (pending user review of findings)

## Propagation findings (for user review)
### South Mtn 143 vs 143-vs-440
- Both runs used identical params: 100 W ERP, txh 126 ft, rxh 6 ft, 45% rain, dbm mode, 3600 m res. Only freq differed (143 vs 440).
- 143: no-cover 22.2%; 0-20km mean: -36.6/-51.3/-57.8/-61.7 (0-2/2-5/5-10/10-15 km); no-cover annuli 40-60km mean -97.6 dBm
- 440: no-cover 25.5%; 0-20km mean: -51.8/-69.9/-76.9/-79.3; 40-60km mean -114.6 dBm
- -> coverage difference is frequency-driven (440 is ~12-15 dB weaker at matched distance), NOT a parameter difference.

### 3 Squares Hollow 146 vs 440
- Identical params (100 W, 100 ft, rxh 6, 45% rain). 146 no-cover 22.0%, 440 no-cover 24.3%.
- 440 weaker everywhere (~15-20 dB by 2-10 km).
- 3SH 440 directional (10-20 km): strongest E/SE (-65.0/-64.8), weakest W/NW (-121.1/-116.4) and N (-105.3); SW -108.5. => Franklin (SW) + Western Cumberland (NW) shadowed by terrain (mountain rim to the W/NW); eastern side has open LOS.

### Lambs Gap 440 (140 ft txh)
- 27.6% no-cover; 0-10 km mean -45.0/-59.3/-77.2 dBm; stronger than 3SH 440 (100 ft) at same distance — consistent with higher antenna.

### EOC (146 MHz, presumably ERP 50 W, txh 60 ft — defaults)
- 26.8% no-cover; full coverage 0-10 km of Carlisle but weak (~-95 to -100 dBm) and weaker in SW sector (-95.2 at 20-30 km vs -101.8 at S... hmm values need final check)
- Carlisle is ~26 km WNW of the EOC site over Franklin county terrain; the weak signal is terrain-shadowed + modest antenna height (60 ft, vs 100-140 ft at other sites), plus 50 W ERP (vs 100 W at repeaters).
