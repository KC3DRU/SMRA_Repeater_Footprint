# CHECKPOINT — SMRA Repeaters (2026-12-02, updated 2026-12-06)

## Done
- Local commit 8d18d6f of starting state
- Coordinates resolved (Lambs Gap, 3 Squares Hollow, South Mtn)
- 5 projections generated (LambsGap_440, 3SquaresHollow_146, 3SquaresHollow_440, SouthMtn_143, SouthMtn_440); all "=== Complete ==="
- QGIS project built + preview rendered (initial state)
- Worker 3: README.md + docs/REDO_INSTRUCTIONS.md drafted
- Worker 4: reviewer fixes (county re-saved EPSG:3857; sites 3857; view extent=county; 0.5 opacity projections+EOC; OpenTopoMap replaced w/ broken Esri World Hillshade (404s); star markers + bold labels w/ 1.2mm buffer)
- Propagation analysis (lead): decoded rasters to dBm; 3SH/SouthMtn directional stats; EOC weak-site analysis

## In progress
- (done 2026-12-06 20:52) WP5 + WP6

## Completed late additions
- (done 2026-12-06) WP6 — EOC regenerated: SMRA_Repeaters/EOC.tif; 7 legacy EOC files scratched (see LOG.md task log) — gray CartoDB Positron basemap (working xyz pattern), red repeater labels, radio-tower marker, county buffer 1.2mm, flagship visibility (visible: basemap + sites + county + South Mtn 143; everything else hidden)

## Remaining
- (done 2026-12-06 22:05) WP7 — EOC 440 added; README/REDO/qgz updated; committed 200b112
- Verify WP5 output (reload verification from disk, preview render)
- README/docs touch-up (basemap mention, 143 flagship visibility)
- Final commit(s) (LOG.md, README, QGIS_scripts, qgz, docs, briefs, .gitignore stray artifacts)
- Final report to user (3 propagation questions + checklist)

## Artifacts
- SMRA_Repeaters/ (gitignored: tifs, ppm, dcf, gpkg, preview.png)
- QGIS_scripts/build_qgis.py (repo: regenerates qgz headlessly)
- QGIS_scripts/radio-tower.svg (SVG marker)
- SMRA_Repeaters.qgz (repo root)
- LOG.md, CHECKPOINT.md, briefs/WP1-WP5, docs/REDO_INSTRUCTIONS.md, README.md

## Added 2026-12-07 (ramps + cut at -110 dBm)
- build_intensity_rasters.py: decoded palette levels below -110 dBm are cleared (no coverage); kept levels (-110..0) map to classes 0..11, one class per 10 dB band
- build_qgis.py: 12-class stepped ramp, classes labelled "-110 dBm" .. "0 dBm" in the legend; every layer starts collapsed in the legend (expanded=False)
- Preview re-rendered; visibility flags unchanged (flagship South Mtn 143 visible; others hidden)
- 11:19 3D: ramp rebuilt at 11:11 as class-index rasters (single-pixel white at antenna cell = cosmetic)
- 2026-12-07 13:52: -110 cut + dBm labels + collapsed layers committed (40022c9)

---

## CalTopo exports (2026-12-07) — lead-owned

Phase: export files for the CalTopo map (user will import tomorrow AM).

- `QGIS_scripts/export_caltopo.py` (new, tracked) — reads the 7 `*_intensity.tif`
  class-index rasters, renders each as an RGBA GeoTIFF (4-class stepped ramp,
  nodata -> alpha 0), keeps source CRS/geotransform exactly, DEFLATE + tiled,
  prints sha256/nodata% per file, exits non-zero if any check fails.
- `CalTopo_exports/` (gitignored) — 7 `.tif` + `Repeater_Sites.geojson` (4 sites:
  Lambs Gap, 3SH, South Mtn, EOC 2M Tower; WGS84 [lon, lat]; name/type/freqs/
  erp/txh/rxh/lat/lon in properties).
- QA performed by lead: CRS=EPSG:4326, geotransform preserved, coverage centroid
  within 34 m of each antenna, all files < 40 MB (largest 2.4 MB).
- Not committed: CalTopo_exports/ stays untracked by design.

---

## Phase 3 — skill audit + README (2026-12-07) — lead-owned

- **Modern README** (`c0f9dcc`): hero image (flagship 143), logo, badges, artifact matrix,
  ramp recipe, repo layout, antenna/freq table. smra_logo.png + docs/hero-preview.png now
  tracked (whitelisted under `*.png` ignore).
- **Skill audit** (worker t40, 357-line proposal): `briefs/WP-SKILL-PROPOSAL.md` — 20 findings
  (Signal-Server: palette-decode, class-index uint8, grayscale OpenTopo basemap, CRS discipline,
  flagship+collapse, multipage layout math, RGBA GeoTIFF CalTopo exports; smraMap: QgsLayoutItemMap
  setExtent bug → PIL-composed pages, ink-measurement gate discipline, privacy-scrub in memory).
- **Skill appended** (lead): qgis-headless-gis §9 — 9.1 decode → class-index rasters; 9.2 stepped
  single-hue ramps; 9.3 grayscale OpenTopo basemap; 9.4 project conventions; 9.5 layout-path
  multipage report; 9.6 smraMap-style page composition; 9.7 RGBA GeoTIFF + GeoJSON exports.
  No duplicates of existing §1-§5.

---

## CalTopo import progress (2026-12-08)

- GeoJSON rename `name` → `title` fixed (commit 3c739ef).
- GeoTIFFs re-exported in EPSG:3857 (commit 3c739ef); validation PASS on all 7.
- Wrong flow found: TIFFs via Map Objects Import button — wrong dialog, "no importable features".
  Correct path: **Map Sheets** (`+ Add` → Map Sheet). User started the Map Sheet upload 2026-12-08.
