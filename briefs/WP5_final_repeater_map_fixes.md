# Worker 5 — Repeater map final fixes (owns SMRA_Repeaters.qgz + SMRA_Repeaters/preview.png + QGIS_scripts/build_qgis.py + QGIS_scripts/radio-tower.svg)

Repo root: /home/rick/data/research/Signal-Server (cd first)
The build script QGIS_scripts/build_qgis.py was built and is functional but has known issues.
Apply these exact changes to build_qgis.py:

1. Basemap: currently XYZ layers to Esri World Hillshade 404 (broken, confirmed). Replace it with
   CartoDB Positron light-gray basemap that actually renders, same xyz pattern as the prior project:
     url: https://a.basemaps.cartocdn.com/light_all/{z}/{x}/{y}.png
     type=xyz&format=image/png&url=...
   Keep name "98 - Gray Basemap", opacity 0.8, visible.

2. Repeater labels: textColor = (255, 0, 0) red (keep Sans Serif 12pt weight 75, 1.2mm white buffer).

3. Repeater marker symbol: replace the star with a slightly larger RADIO TOWER silhouette.
   Approach: write the SVG to QGIS_scripts/radio-tower.svg (simple tower: triangular lattice mast +
   radiating arcs, single dark color + optional white stroke, no external image references) and use
   QgsSvgMarkerSymbolLayer with that path, ~5mm, dark red/black fill with white stroke.
   Keep marker's size ~5mm. Verify the marker renders in the preview.

4. County lines labels: give them the SAME border feature the repeater labels have — enable the white
   buffer and bump to 1.2mm (currently 0.35mm). Keep Sans Serif 17pt weight 75.

5. FLAGSHIP VISIBILITY FLAG (do this in build_project() after all layers are added):
   - Visible on open: 98 - Gray Basemap, 60 - Repeater Sites, 70 - County Lines, "80 - South Mtn 143"
   - Hidden on open (toggleable, user turns on as needed): 90 - EOC, "80 - Lambs Gap 440",
     "80 - 3 Squares Hollow 146", "80 - 3 Squares Hollow 440", "80 - South Mtn 440"
   Implementation: after project.addMapLayer for each layer, call the layer-tree node setChecked(False)
   for the hidden ones (e.g. node = project.layerTreeRoot().findLayer(name).layerNode(); node.setChecked(False))
   BEFORE project.write(). Do NOT hide the basemap/sites/county/143.

6. Preview render: render only the initially-visible layers (Sites + County + basemap + South Mtn 143),
   not all layers. The preview then reflects exactly what a user sees on open.

Constraints: do NOT use git. Do NOT modify any .tif/.ppm/.dcf or data files. Keep the same output names
(SMRA_Repeaters.qgz, SMRA_Repeaters/preview.png). Do not modify docs/README.md or the briefs.
Do NOT delete the previous qgz before the new one is written and validated.

Verification output required (must print, from a fresh reload of the qgz from disk):
- Layer tree top->bottom: name, type, opacity, visible flag, CRS
- County extent stored as default view extent, rotation, scales-off
- Red repeater label color + buffer enabled; county label buffer enabled (1.2mm)
- Preview re-rendered, timestamp printed
- Report any errors encountered

Finish with the literal line WP5-DONE.
