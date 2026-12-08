# WP-SKILL-PROPOSAL — additions for `qgis-headless-gis`

Scope: Audit of two headless-QGIS projects for lessons not yet covered by the
`qgis-headless-gis` skill — (1) Signal-Server (`/home/rick/data/research/Signal-Server`,
RF coverage maps): intensity-raster decoding, stepped single-hue ramps,
`QgsPalettedRasterRenderer` exactness, grayscale OpenTopoMap basemap, multipage US Letter
report, RGBA GeoTIFF CalTopo exports; (2) smraMap (`/home/rick/data/research/smraMap`,
privacy-aware EOC membership maps): print-pipeline lessons, verification discipline,
project-structure conventions. smraMap data/ contents were NOT read (member PII); only
process docs, briefs (process-only), gis/*.md and print-layout notes. Nothing in the
proposal quotes member data.

All file references are `path:line` (repo-relative for Signal-Server; full relative path
for smraMap). No invented history — where a value could not be verified, it is marked
"unverified".

---

## Audit findings

### Signal-Server

1. **Decode the RGB coverage raster by palette, never by channel.** The .dcf palette is
   non-monotonic in every channel, so a channel-driven ramp inverts the map (red = strong →
   green = 0 → pale). Learnt in briefs/WP11_intensity_rasters.md:1-18 (the green-channel
   mistake) and fixed by nearest-palette-color decode. The shipped decoder:
   `QGIS_scripts/build_intensity_rasters.py:95-131` — PIL → uint8 RGB, packed 32-bit pixel
   ids (`r*65536 + g*256 + b`), `np.unique(..., return_inverse=True)` (~17 unique values),
   nearest-palette lookup per unique id (`build_intensity_rasters.py:106-121`). White
   (255,255,255) → nodata. Result: single-band uint8 class index, values 0..3, 255 = no
   coverage, TILED/BLOCKXSIZE=256 (`build_intensity_rasters.py:129-135`).
2. **Cut low levels instead of clipping.** Levels below -110 dBm are cleared, not clamped
   to a class (`CUT_DBM = -110`, `build_intensity_rasters.py:33,114-118`). The class is
   `int((dBm + 110) // 30)` — 4 classes, 30 dB per class, one class per three 10-dB bands
   (`build_intensity_rasters.py:34,54,118`). The docstring records the mapping in full
   (`build_intensity_rasters.py:1-21`).
3. **Skip-if-current.** `build_intensity_rasters.py:82-87` skips a file whose sibling is
   newer — cheap rebuilds; prints `sha256[:16]` (`build_intensity_rasters.py:133-135`).
4. **Single-hue ramp: middle color of each 3-class grouping, not the raw endpoint.**
   `_middle_class_color` interpolates `t = (3i+1)/11.0` (`QGIS_scripts/build_qgis.py:163-168`)
   and `apply_ramp` builds 4 classes with legend labels "Layer i, (bottom) - (top)"
   (`build_qgis.py:170-195`). This is the same color family the CalTopo export writes
   (`export_caltopo.py:15-26`), so screen and print agree.
5. **`QgsPalettedRasterRenderer` exactness — two gotchas.** (a) The sip binding rejects a
   `QgsRasterLayer` as the ctor argument; use `QgsPalettedRasterRenderer(None, 1, classes)`,
   then `setInputBand(1)` and `setInput(layer.dataProvider())` wrapped in try/except
   (`build_qgis.py:188-192`). (b) Classes are `QgsPalettedRasterRenderer.Class(value,
   QColor, label)` with **class index as the value** (0..3), not a normalized float — the
   input band is already class-indexed, so there is no quantization mismatch (`build_qgis.py:185-190`).
6. **Grayscale basemap: OpenTopoMap XYZ + raster hueSaturation filter.** URL uses a fixed
   subdomain `a` (XYZ does not support `{s}`); raster-layer filter `saturation = -100`,
   on=True, opacity 0.20 so coverage pops (`build_qgis.py:213-222`; docs in
   `SMRA_Repeaters/README.md:7-11`, briefs/WP8_opentopo_gray.md:1-27 — the original
   CartoDB Positron attempt was superseded by OpenTopoMap).
7. **Vector layers must be project CRS (3857).** `ensure_county_3857()` re-saves the county
   gpkg in EPSG:3857 if not already, validates, then replaces the original — to avoid the
   "performing transformations" dialog on open (`build_qgis.py:129-161`). The sites layer
   is written in 3857 too (`build_qgis.py:303-321`). Rasters stay EPSG:4326 (they handle
   the reprojection themselves).
8. **Flagship visibility + collapsed legend.** Only basemap + sites + county + South Mtn
   143 visible; everything else hidden but toggleable; `node.setItemVisibilityChecked()`
   (not setChecked) (`build_qgis.py:341-349`). Every layer collapsed in the legend via
   `setExpanded(False)`, wrapped in try/except (`build_qgis.py:450-456`). Verified from a
   fresh reload (visible/expanded/opacity/CRS per layer, printed, `build_qgis.py:458-494`).
9. **Default view + reload verification.** `setDefaultViewExtent(county extent)`,
   `setUseProjectScales(False)`, `setDefaultRotation(0.0)`, then `project.write(...)` and a
   fresh `QgsProject().read(OUT_QGZ)` prints the persisted defaults (`build_qgis.py:443-456`,
   `build_qgis.py:458-494`; process note in LOG.md:53). Same discipline for labels: buffer
   enabled + size read back from a reloaded project (`build_qgis.py:486-494`).
10. **Multipage US Letter report — scene positioning.** `pagePositionToLayoutPosition(page_idx,
    QgsLayoutPoint(x,y,Millimeters))` maps per-page (mm) coordinates into scene coordinates
    (`build_report.py:115-118`). `setFixedSize(...)` then `setPos(scene_of(...))` — fixed
    size first, then position (`build_report.py:120-134, 136-150`). Map frame aspect =
    county extent aspect (247.8/141.9) so the full county set is visible (`build_report.py:241-243`).
    Print-time override: coverage rasters set to opacity 1.0 for the report (`build_report.py:146-148`).
11. **PDF export — real text, not raster.** `QgsLayoutExporter.PdfExportSettings`:
    `dpi=150`, `rasterizeWholeImage=False`, `forceVectorOutput=True`,
    `textRenderFormat = Qgis.TextRenderFormat.AlwaysText` (`build_report.py:275-279`).
    Text is selectable/searchable in the shipped PDF.
12. **RGBA GeoTIFF CalTopo exports.** `export_caltopo.py:64-101`: read source via
    `osgeo.gdal` (no QGIS app), keep source geotransform + projection **verbatim**
    (`GetGeoTransform()`/`GetProjection()`, never recomputed from extents), bands
    R,G,B,A with alpha = 0 on nodata, else 255 (`export_caltopo.py:72-88`), DEFLATE +
    TILED + 256 blocks (`export_caltopo.py:86-89`), source metadata copied
    (`export_caltopo.py:93-95`). Validation re-reads the output and asserts: dims, authid
    (substring fallback included, `export_caltopo.py:114-120`), geotransform to 1e-12
    (`export_caltopo.py:122-123`), band count, nodata alpha count == source nodata count
    (`export_caltopo.py:124-127`), size < 40 MB, sha256 (`export_caltopo.py:133-149`).
    GeoJSON: `[lon, lat]` point order, EPSG:4326 `crs` block, properties, json.load
    re-parse + per-feature PASS lines (`export_caltopo.py:153-204`).
13. **Class colors shared between screen and print.** The CalTopo export bakes the same
    middle-color-per-group values the QGIS ramp uses (`export_caltopo.py:15-26` vs
    `build_qgis.py:163-168`), so the print sheets match the interactive map.

### smraMap

14. **The layout engine is unreliable in 3.44.7 — branch B is the fix.** Measured:
    `QgsLayoutItemMap` vertical window ignores content (`probe_vertical_window.py`: an
    off-screen probe rectangle produced 0 pixels, county boundary did not move a pixel);
    `setExtent` is asymmetric — 16.6 mm requested top padding came back 44.4 mm, and
    growing `yMaximum` changed **both** margins; the layout-era "invisible margin polygon"
    fix is dead. Legacy layout pitfalls (labels need `setPos` not `setRect`; legends
    unplaceable; pictures render nothing; `LayoutInches` inflates text; profile dpi=300;
    `removeLayout` segfaults). Solution: no `QgsPrintLayout` anywhere — each page is
    `QgsMapRendererParallelJob` (honours `setExtent` exactly, verified by `visibleExtent`
    read-back) → pasted onto a white PIL canvas → text/key drawn with PIL → saved as one
    PDF (`gis/wp5_print.py:23-46`, `gis/STATUS_PRINT.md:61-73`).
15. **Verification is the product, and the gate must fail first.** `verify_pdf`
    re-rasterizes the shipped PDF with `pdftoppm` and re-measures margins/fills/widths
    per page (`gis/wp5_print.py:3052-3091`, `print_size_gate.py:117-122`). Margin gates
    are self-tested before they ship: an ink-flush mask must fail, a 2.5 mm-clear frame
    must pass (`gis/STATUS_PRINT.md:101-117`, `gis/wp5_print.py:3016-3051`). Page size is
    5100×3300 px (17×11 in @300 dpi), not the "obvious" 150 dpi output.
16. **Measure the honest ink, not the intended ink.** Fill containment must measure the
    FRAMED county, not neighbour borders that run off the window: `70 - County Lines`
    draws all 8 counties; `_county_pixel_mask` = county polygon dilated 4.5 mm
    (`gis/wp5_print.py:1544-1560`). OSM residential pink `#fde5e3` (r−g 24, r−b 26) passes
    a loose `pinkish` predicate and made the fill gate measure basemap noise — use a
    stricter `fillish` (r−g>28 AND r−b>30) above the whole pink family (`gis/STATUS_PRINT.md:84-89`).
    `EXTENT_PAD=0.09` gives ≥12 mm margins by construction on empty pages; a fit-zoom
    pass handles the tight ones (`gis/STATUS_PRINT.md:90-91`, `gis/wp5_print.py:1610+`).
17. **Raster text trade-off, stated honestly.** The PIL route sacrifices selectable text
    (`pdffonts` reports nothing; the privacy guard's `text_layer: absent` is not a pass
    for the PDF). Mitigation: privacy scrub runs **in memory** before any page is judged —
    `privacy_scrub_operators()` rewrites the Operators label expression in memory
    (`"CallSign - FirstName"` → `"CallSign"`), the project is never written, and
    `--check` asserts the scrub stuck (`gis/wp5_print.py:3540-3561`, `gis/STATUS_PRINT.md:69-73`).
    Note: this is here as a process lesson, not a GIS lesson.
18. **Label-vs-dot suppression on the screen map.** A suppressed *label* never means a
    suppressed *feature*: dots always drawn, names dropped at crowded zooms; verified by
    pixel-identical marker rasters with labels on vs off (median 95/107 names at 1:100k,
    10/10 at 1:25k; the skill already covers the declutter proof).
    Cite: `gis/USAGE.md:27-37`, README.md equivalent workflow.
19. **Bound unchecked renders: measure the scale of the thing you think is small.**
    A nine-page plan was calibrated against absolute floors written for the five-page sheet;
    Juniata's single-row roster table produces ~2,464 dark pixels vs a 4,000-pixel floor —
    the gate refused both correct pages. Gates must be re-derived per sheet, not inherited
    (`gis/DESIGN_NINE_PAGES.md:7-32`).
20. **Conventions:** flagship-first visibility is shared with Signal-Server (both projects
    hide all but one raster on open). smraMap's two basemap layers are opt-out for
    call-site use (`data/README_DATA.md:73-91`, `gis/USAGE.md:111-120`).

---

## Proposed skill additions

Append the following 7 subsections to
`/home/rick/.agents/skills/qgis-headless-gis/SKILL.md` (after §8, before the closing rule —
no: after §8, as new §9 with sub-§9.1..9.7; keep §8 as the quick reference). Each is written
to be pasted in as-is. Recipes use the Signal-Server scripts as worked examples
(`QGIS_scripts/build_intensity_rasters.py`, `build_qgis.py`, `build_report.py`,
`export_caltopo.py`) and smraMap's `gis/wp5_print.py` where applicable.

### 9.1 Decode RGB coverage rasters to class-index intensity GeoTIFFs

**When:** a raster comes out as RGB "signalserver-style" palette image (signal values painted
into a fixed color table) and you need a renderable, inspectable coverage layer.

**Recipe.** Read with PIL → `np.array(...).astype(np.uint8)` (H,W,3). Parse the sibling
`.dcf` (`r'([+-]?\d+):\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)'`). Pack pixels as `r*65536 + g*256 + b`
(uint32), `unique, inv = np.unique(packed, return_inverse=True)` — a 16-entry palette gives
~17 unique values. For each unique id: if white (255,255,255) → nodata; else nearest palette
color (plain RGB distance over ~16 entries) → decoded dBm. Write a single-band **uint8** GeoTIFF
via `osgeo.gdal` (`GDT_Byte`, TILED=YES, BLOCKXSIZE=256, BLOCKYSIZE=256), `SetNoDataValue(255)`,
same geotransform + projection copied verbatim from source, `band.WriteArray(class_idx)`
once (no row chunks). Skip-if-current: `dst.stat().st_mtime >= src.stat().st_mtime`.

**Cut, don't clip.** Pick an amplitude floor (e.g. -110 dBm) and *clear* pixels below it to
nodata, do not clamp them to a class. Map each decoded level to a class by integer division
over a uniform band width (`int((dBm + 110) // 30)` → 4 classes, 30 dB each). One class per
3×10-dB band is the honest granularity — it matches the palette family the simulator printed.

**Pitfall.** Do NOT drive the ramp off a single channel (green is not monotonic in signal —
red = strong → green = 0 → pale, inverting the map). And do not write float intensity in the
band: `QgsPalettedRasterRenderer` matches class indices exactly; a float ramp re-quantizes
and drifts.

### 9.2 Stepped single-hue ramps with `QgsPalettedRasterRenderer`

**When:** class-indexed uint8 rasters + 4-8 classes, dark = strong, pale = weak, one hue per site.

**Recipe.** Palette endpoints per site (pale → dark). Middle color of each 3-class grouping:
`t = (3i + 1) / 11.0`, interpolate pale→dark per channel. Class labels read as
"Layer i, (bottom) - (top)" over the band covered. Create the renderer with **no
layer argument** (`QgsPalettedRasterRenderer(None, 1, classes)`), `setInputBand(1)`,
then `try: renderer.setInput(layer.dataProvider())` — the sip binding rejects a raster
layer as the ctor argument; setting opacity after attaching the input is stable. Assign the
renderer; `layer.setOpacity(0.5)`; if oranges and purples must coexist with a gray basemap,
0.5 is the working value (the report layer forces opacity 1.0 separately).

**Pitfall.** Keep class colors and labels identical between the screen project and the
print/GeoTIFF export path — bake the same middle-color values into both. If the print and
screen disagree in hue, you shipped two ramps.

### 9.3 Grayscale OpenTopoMap basemap

**When:** OpenTopoMap XYZ tiles, grayscale, low opacity, underneath everything.

**Recipe.** `QgsRasterLayer("type=xyz&format=image/png&url=https://a.tile.opentopomap.org/{z}/{x}/{y}.png", ...)`
(fixed subdomain `a` — XYZ does not support `{s}`). `hf = basemap.hueSaturationFilter();
hf.setSaturation(-100); hf.setOn(True); hf.setInvertColors(False)`. `setOpacity(0.20)`
(or a defensible fraction of the basemap-only case). Name it last in the layer stack (it
paints first with `setLayers` order reversed — see skill §4).

**Pitfall.** Don't re-derive the gray effect in the renderer — a saturation filter belongs
on the raster layer, not in a color ramp. If you replace the basemap, keep opacity and filter
visible in the reload output, not just in the code.

### 9.4 Project conventions: CRS discipline, flagship visibility, collapsed legend

**When:** headless rebuild of a project with vector layers, hidden-but-toggleable rasters,
and a flagship layer that must be the only raster on open.

**Recipe.**
- Project CRS = whatever the vector layers are in (EPSG:3857 for the SMRA projects). Re-save
  any vector gpkg into that CRS (validate, then replace) — leaving a 4326 vector layer in a
  3857 project triggers a "performing transformations" dialog on open. Rasters stay in their
  native (4326) CRS.
- Flagship visibility: after all layers are added, walk `project.layerTreeRoot().findLayers()`
  and `node.setItemVisibilityChecked(name in keep_visible_set)`. Hidden layers must stay
  toggleable — do NOT remove them.
- Collapse the legend: `node.setExpanded(False)` per layer, wrapped in try/except.
- Default view: `setDefaultViewExtent(county_extent)`, `setUseProjectScales(False)`,
  `setDefaultRotation(0.0)`, then `project.write(...)`.
- **Reload from disk** (fresh `QgsProject()`, `read(OUT_QGZ)`) and print: per-layer name, type,
  opacity, visible, expanded, CRS; view defaults; label buffers read back from a reloaded
  project — never trust the in-memory project.

**Pitfall.** Do not reload the project after editing and treat the printed values as truth —
they are what the project reports on open, which is the entire point of the check. If a
default doesn't persist, the layer tree or the writer was wrong; find it before adding more
layers.

### 9.5 Multipage print report (QGIS layout path — for short, text-heavy reports)

**When:** 3-12 pages, text blocks + one map per page, vector text, US Letter landscape.

**Recipe.** `QgsProject().read(OUT_QGZ)` for the data; `QgsPrintLayout(proj)`;
`layout.pageCollection().addPage(QgsLayoutItemPage.create(layout))` with
`QgsLayoutSize(11, 8.5, Qgis.LayoutUnit.Inches)`; per page, a `scene_of(page_idx, x_mm, y_mm)`
helper wrapping `pc.pagePositionToLayoutPosition(page_idx, QgsLayoutPoint(x, y, Millimeters))`.
Each item: `setFixedSize(QgsLayoutSize(w,h,Millimeters))` **then** `setPos(scene_of(...))`.
Map item: `m.setFixedSize(...)`, `m.setPos(scene_of(...))`, `m.setExtent(extent)`,
`m.setKeepLayerSet(True)`, `m.setLayers([...])` — print-time override: set coverage rasters to
**opacity 1.0** inside the map item only (don't mutate the project). Aspect the map frame
from the county/reference extent so the full AOI fits. Export via `QgsLayoutExporter` with
`dpi=150`, `rasterizeWholeImage=False`, `forceVectorOutput=True`,
`textRenderFormat = Qgis.TextRenderFormat.AlwaysText`.

**Pitfall.** `setFixedSize` **before** `setPos` — the scene coordinates come from the
fixed-size + page-position transform; a reversed order yields off-page items. If you print a
map with an `QgsLayoutItemMap`, also test whether the vertical window behaves (see 9.6) —
every sign of wobble means switch to 9.6. Always export with `AlwaysText`; a rasterized PDF
loses searchability and is indistinguishable from a texture paste at a glance.

### 9.6 Page-composition print pipeline (smraMap-style) for maps that move

**When:** maps where the frame must be exact, content must never run off the window, and
you want a pixel-verified ship.

**Recipe.** No `QgsPrintLayout` anywhere. For each page: `QgsMapSettings` (background white,
output size = page px at 300 dpi, extent = computed from AOI with pad + a fit-zoom pass) →
`QgsMapRendererParallelJob` → `job.renderedImage()` → paste onto a white PIL canvas →
draw title/keys/footer/tables with PIL/DejaVu → `img.save(PDF, resolution=300, save_all=True)`.
Verify: `pdftoppm -png -r 300 PDF stem` (assert each page exists), read the PNGs with PIL,
assert margins ≥ target mm on all four sides per page, count ink/fill pixels, all printed
numbers. Planted-failure selftests first (an ink-flush frame must fail).

**Measure what you think is small.** Neighbour-county borders run off a small window
pixel-flush while the framed county has 38 mm of air — gate on the framed county, not every
green line (`_county_pixel_mask` = county polygon dilated 4.5 mm). Basemap-pink tints pass
a loose `pinkish` predicate — use a stricter `fillish` (r−g>28 AND r−b>30) for containment.
Absolute floors (ink pixels, page margins) are **calibrated per sheet** — re-derive them
for a new page count; they refuse correct pages when kept (Juniata: 2-row roster ≈ 2,464
pixels vs a 4,000-pixel floor).

**Pitfall.** `QgsLayoutItemMap.setExtent` does not do what the docs say (3.44.7): vertical
window is asymmetric and ignores content — content probes return zero pixels and the county
border did not move a pixel, and doubling `yMaximum` changed both margins. Horizontal is
exact. If a layout map page looks wrong, trust 9.5's failure diagnostics and switch to the
pil-imposed route. Trade-off you accept: raster text (not searchable; `pdffonts` reports
nothing); privacy guards catalogue PDF pixel content as unsearched. Mitigate with an
in-memory label scrub (`privacy_scrub_operators()` style: rewrite the label expression to
`"CallSign"` in memory, never write the project) and assert the scrub stuck before judging
any page.

### 9.7 RGBA GeoTIFF CalTopo-style exports (and GeoJSON)

**When:** a raster must be re-exported for a web/app map (CalTopo/Google Earth) with full
transparency on nodata. QGIS stays out of the loop.

**Recipe.** `osgeo.gdal.Open(src)` + numpy → bands R,G,B,A; alpha = 255 where data, 0 on
nodata (the `nodata` value read from the source, e.g. 255). Keep `GetGeoTransform()` and
`GetProjection()` **verbatim** from source (never recompute). `COMPRESS=DEFLATE` +
`TILED=YES` + 256 blocks. Re-read the output and assert: dims equal source; authid is
EPSG:4326 (check the WKT, don't trust the filename); geotransform matches to 1e-12; band
count == 4; count of alpha==0 in output == count of source nodata (±1); file size < 40 MB;
print sha256 + size + nodata %. GeoJSON: `[lon, lat]` order, `crs` block naming EPSG:4326,
properties (name/type/freqs/erp/txh/rxh/lat/lon), `json.load()` re-parse + per-feature PASS
lines.

**Pitfall.** Axis-aware CRS: a re-save that "looks like" the same EPSG:4326 but dropped the
`PROJ6` axis mapping is a silent failure — assert `IsSame(src_srs)`, not just the name.
Don't recompute the geotransform from extents; copy it. Don't hardcode the expected width —
assert it equals the source. Anything below an amplitude cut is nodata, never a class.

---

## Do NOT duplicate (already in `qgis-headless-gis`)

1. **Spatial joins + dtype/axis-order traps** (§1-§2) — geopandas `dtype=str`, `within` vs
   `intersects`, EPSG:4269 axis mapping, `OGRGeometryShadow` `.Clone()`.
2. **GeoPackage write-magnet discipline** (§3) — chmod 0444, never `setReadOnly`, no
   `nolock=1` URI, `SMRA_GPKG_WRITABLE` env opt-out, container-rewrite vs geometry-changed.
3. **Graduated-renderer NULL paint / NULL class** (§4, §5) — a graduated renderer paints
   nothing for NULL; assert joined values + class strings match the CSV. (Adjacent to 9.2 —
   the paletted renderer is the dual: classes have explicit values and match the class
   index exactly.)
4. **Pixel census / opacity-vs-fill proof** (§5) — `setOpacity` round-trips into the .qgz;
   the fill-symbol opacity no-op; single-color census on known polygons; zero-class on a
   real basemap; ΔE under deuteranopia/protanopia; declutter proof (labels-off pixel-identical).
5. **XYZ/ArcGIS URL patterns and tile subdomain handling** (§4) — the `{s}` subdomain
   does not exist in the XYZ provider; keep that out of 9.3 and inherit it from §4.
6. **Bound validation via a second engine / clean-but-wrong checks** (§7) — a check must
   read its expectation from a literal, never from the thing it checks.

---

## Apply checklist (for the lead)

1. Read `/home/rick/.agents/skills/qgis-headless-gis/SKILL.md` and confirm the 6 "Do NOT
   duplicate" items above are present (they are — §§1-5).
2. Append the 7 subsections (9.1-9.7) verbatim to the skill, after §8 "Quick reference" and
   before the file's closing rule, keeping the § numbering (§9 with `9.1`-`9.7` sub-steps).
3. Verify the appended text renders (Markdown headings + code fences); the skill is plain
   Markdown — no YAML front matter change.
4. Confirm the new subsections do not re-state skill §1-§5 examples (no duplicate spatial
   join, gpkg-readonly, graduated-NULL or opacity-no-op material); only the
   paletted-renderer dual and the basemap recipe are new.
5. Sanity-check: `grep -n "9\.[1-7]" ~/.agents/skills/qgis-headless-gis/SKILL.md` — 7 hits.
6. Re-verify skill renders in the MarkText or plain preview and that no subsection exceeds
   ~30 lines; the whole addition should land under ~180 lines.
7. Report the append + any deviations back to the lead.

---

## Known gaps / unverified

- The exact vertical-window failure numbers (16.6 mm → 44.4 mm; probes at 0 px) come from
  `gis/wp5_print.py:34-38` and `gis/STATUS_PRINT.md:78-101` — cited as measured, not re-run
  by this audit.
- Signal-Server's `build_report.py` (the layout path) is believed functional — pages ship
  with selectable text — but I did NOT re-run it during this audit; no "let me verify the
  PDF" claim is made here beyond what the repo's own README/report docs assert.
- smraMap's `verify_pdf`/`fit_raster` line numbers are cited from the function signature,
  not from a re-run; the repo's own STATUS/CHECKPOINT docs record the measured margins.
- smraMap briefs were skimmed for process content only; no member PII was read or quoted.
