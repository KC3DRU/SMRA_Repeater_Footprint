# Worker 1 — SMRA Signal Projections (only this worker owns SMRA_Repeaters/)

Repo root: /home/rick/data/research/Signal-Server (cd there first)

Task: run FIVE propagation projections via `bash ./run_signal.sh` and produce 5 GeoTIFFs in `SMRA_Repeaters/`.

Sites (lat, lon, freq, txh in feet):
1. Lambs Gap     — 40.30553, -77.006999, 440 MHz, 140 ft
2. 3 Squares Hollow (146) — 40.2215091, -77.5326261, 146 MHz, 100 ft
3. 3 Squares Hollow (440) — 40.2215091, -77.5326261, 440 MHz, 100 ft
4. South Mtn (143) — 40.078253, -77.223957, 143 MHz, 126 ft
5. South Mtn (440) — 40.078253, -77.223957, 440 MHz, 126 ft

Command pattern (run from repo root):
  bash ./run_signal.sh -sdf ./demFiles -lat <LAT> -lon <LON> -f <FREQ> -erp 100 -txh <TXH> -rxh 6 -o SMRA_Repeaters/<OUTPUT_BASE>

Output base names:
  SMRA_Repeaters/LambsGap_440
  SMRA_Repeaters/3SquaresHollow_146
  SMRA_Repeaters/3SquaresHollow_440
  SMRA_Repeaters/SouthMtn_143
  SMRA_Repeaters/SouthMtn_440

Before starting: mkdir -p SMRA_Repeaters. Then run the five commands SEQUENTIALLY (one at a time — do not parallelize). Each run may take several minutes. Do not modify run_signal.sh or any other files. Do not run git. Do not touch anything outside SMRA_Repeaters/.

Done criteria: every run ends with "=== Complete ===" and a <base>.tif file exists and is > 1 MB under SMRA_Repeaters/. If a run errors, write the exact error to SMRA_Repeaters/WP1_ERRORS.log and keep going with the next site.

At the very end: print a short summary (5 lines, one per run: base, tif size, status) then write the literal line WP1-DONE and stop.
Do NOT attempt the QGIS build — that is Worker 2's job.
