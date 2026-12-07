#!/usr/bin/env python3
"""Build SMRA_Repeaters.qgz headlessly with PyQGIS.

Run from repo root:  python3 QGIS_scripts/build_qgis.py

Layers (bottom -> top), matching the prior project's layer panel conventions:
  98 - Gray Basemap       (OpenTopoMap XYZ tiles, saturation=-100 grayscale, opacity 0.33)
  91 - EOC 440             (SMRA_Repeaters/EOC_440_intensity.tif, stepped purple ramp, opacity 0.5, hidden on open)
  90 - EOC                  (SMRA_Repeaters/EOC_intensity.tif, stepped purple ramp, opacity 0.5, hidden on open)
  80 - Lambs Gap 443 / 3 Squares Hollow 146 / 3 Squares Hollow 444 /
       South Mtn 143 / South Mtn 440   (5 individually toggleable intensity GeoTIFFs, opacity 0.5)
       Rasters are single-band "intensity" GeoTIFFs (see QGIS_scripts/build_intensity_rasters.py),
       drawn with a stepped paletted renderer — single-hue per site, dark = strong, pale = weak:
         Blue = Lambs Gap | Orange = 3 Squares Hollow | Red = South Mtn | Purple = EOC (Flagship = South Mtn)
  70 - County Lines         (SMRA_Repeaters/county_lines.gpkg, 17pt bold labels, EPSG:3857)
  60 - Repeater Sites       (3 points, 12pt bold labels, EPSG:3857)

Outputs:
  SMRA_Repeaters.qgz         (the project)
  SMRA_Repeaters/preview.png (render of the project)
"""
import os
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT_DIR = REPO / "SMRA_Repeaters"
EOC_TIF = REPO / "SMRA_Repeaters" / "EOC_intensity.tif"
EOC_440_TIF = REPO / "SMRA_Repeaters" / "EOC_440_intensity.tif"
OUT_QGZ = REPO / "SMRA_Repeaters.qgz"
PREVIEW_PNG = OUT_DIR / "preview.png"
COUNTY_GPKG = OUT_DIR / "county_lines.gpkg"
SITES_GPKG = OUT_DIR / "repeater_sites.gpkg"

RASTERS = [
    ("Lambs Gap 443",        "LambsGap_440_intensity.tif"),
    ("3 Squares Hollow 146", "3SquaresHollow_146_intensity.tif"),
    ("3 Squares Hollow 444", "3SquaresHollow_440_intensity.tif"),
    ("South Mtn 143",        "SouthMtn_143_intensity.tif"),
    ("South Mtn 440",        "SouthMtn_440_intensity.tif"),
]

# single-hue stepped palettes: pale = weak, dark = strong. Site hue mapping:
#   Blue = Lambs Gap, Orange = 3 Squares Hollow, Red = South Mtn, Purple = EOC.
PALETTES = {
    "Lambs Gap 443":        ("#eaf3ff", "#0a3a8c"),
    "3 Squares Hollow 146": ("#fff2e3", "#d64e00"),
    "3 Squares Hollow 444": ("#fff2e3", "#d64e00"),
    "South Mtn 143":        ("#ffe5e1", "#b81919"),
    "South Mtn 440":        ("#ffe5e1", "#b81919"),
    "EOC":                  ("#f2e9fb", "#5f2a86"),
    "EOC 440":              ("#f2e9fb", "#5f2a86"),
}

# one point per named repeater
SITES = [
    ("Lambs Gap",        40.30553,  -77.006999),
    ("3 Squares Hollow", 40.2215091, -77.5326261),
    ("South Mtn",        40.078253,  -77.223957),
]

PROJECT_CRS = "EPSG:3857"
TEXT_COLOR = (26, 26, 26)
BUFFER_COLOR = (255, 255, 255)

from qgis.core import (
    QgsApplication, QgsProject, QgsRasterLayer, QgsVectorLayer,
    QgsHueSaturationFilter,
    QgsReferencedRectangle,
    QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsField,
    QgsFeature, QgsGeometry, QgsPointXY,
    QgsPalLayerSettings, QgsVectorLayerSimpleLabeling, QgsTextFormat,
    QgsTextBufferSettings, QgsSingleSymbolRenderer, QgsSymbol,
    QgsSimpleMarkerSymbolLayer, QgsSvgMarkerSymbolLayer, QgsSimpleLineSymbolLayer,
    QgsMapSettings, QgsMapRendererSequentialJob, QgsVectorFileWriter, Qgis,
    QgsPalettedRasterRenderer,
)
from PyQt5.QtGui import QColor, QFont
from PyQt5.QtCore import QSize, QVariant


_APP = None


def init_app():
    global _APP
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    _APP = QgsApplication([], False)
    _APP.initQgis()
    return _APP


def make_text_format(size_pt, weight, buffer_mm=1.2, text_color=TEXT_COLOR):
    """Sans Serif label text with a white halo. weight 75 = bold (~bold-ish),
    50 = normal (Qt QFont weights). Buffer is always enabled."""
    tf = QgsTextFormat()
    f = QFont("Sans Serif", size_pt)
    f.setWeight(weight)
    tf.setFont(f)
    tf.setSize(size_pt)
    tf.setSizeUnit(Qgis.RenderUnit.Points)
    tf.setColor(QColor(*text_color))
    tf.setOpacity(1.0)
    buf = QgsTextBufferSettings()
    buf.setEnabled(True)
    buf.setSize(buffer_mm)  # mm
    buf.setSizeUnit(Qgis.RenderUnit.Millimeters)
    buf.setColor(QColor(*BUFFER_COLOR))
    buf.setOpacity(1.0)
    buf.setFillBufferInterior(False)
    tf.setBuffer(buf)
    return tf


def add_labels(layer, field_name, text_format, placement):
    settings = QgsPalLayerSettings()
    settings.fieldName = field_name
    settings.isExpression = False
    settings.enabled = True
    settings.drawLabels = True
    settings.centroidWhole = True
    settings.centroidInside = False
    settings.placement = placement
    settings.setFormat(text_format)
    layer.setLabeling(QgsVectorLayerSimpleLabeling(settings))
    layer.setLabelsEnabled(True)



def ensure_county_3857():
    """County gpkg must be EPSG:3857 (same as the project). Vector layers in a
    different CRS than the project trigger a "performing transformations"
    dialog on open. Re-save to a temp file, verify, then replace the original.
    """
    if not COUNTY_GPKG.exists():
        raise SystemExit(f"Missing county lines: {COUNTY_GPKG} (run Phase A first)")
    src = QgsVectorLayer(str(COUNTY_GPKG), "probe", "ogr")
    if not src.isValid():
        raise SystemExit(f"Invalid county layer: {COUNTY_GPKG}")
    if src.crs().authid() == "EPSG:3857":
        return
    tmp = COUNTY_GPKG.with_name("county_lines.tmp.gpkg")
    tmp.unlink(missing_ok=True)
    err, msg = QgsVectorFileWriter.writeAsVectorFormat(
        src, str(tmp), "", QgsCoordinateReferenceSystem(PROJECT_CRS), "GPKG"
    )
    if err:
        tmp.unlink(missing_ok=True)
        raise SystemExit(f"Failed to re-save county layer: {msg}")
    check = QgsVectorLayer(str(tmp), "check", "ogr")
    if not check.isValid() or check.crs().authid() != "EPSG:3857":
        tmp.unlink(missing_ok=True)
        raise SystemExit("Re-saved county layer failed validation")
    tmp.replace(COUNTY_GPKG)
    print(f"County layer re-saved in EPSG:3857 (was {src.crs().authid()})")



def _hex_rgb(c):
    c = c.lstrip("#")
    return [int(c[i:i+2], 16) for i in (0, 2, 4)]


def _middle_class_color(i, pale, dark):
    """Middle color of group i=0..3: color of old 12-class ramp class (3i+1),
    i.e. the middle class of the 3-class grouping i*3..i*3+2."""
    t = (3 * i + 1) / 11.0
    return tuple(int(round(pale[j] + (dark[j] - pale[j]) * t)) for j in range(3))


def apply_ramp(layer, pale_hex, dark_hex, n_classes=4):
    """Attach a stepped single-hue paletted renderer: class index 0..N-1, pale=weak (0).

    Pixels arrive as uint8 class indices 0..N-1 (255 = nodata), so the renderer
    matches exactly with no quantization mismatch. Each class color is the middle
    color of its 3-class grouping (old 12-class ramp -> middle class of the group), and the
    legend label reads as "Layer N, (bottom) - (top)" over the band covered.
    """
    pale = _hex_rgb(pale_hex)
    dark = _hex_rgb(dark_hex)
    classes = []
    for i in range(n_classes):
        col = _middle_class_color(i, pale, dark)
        bottom = -110 + 30 * i   # 3 classes x 10 dB per group = 30 dB per class
        top = bottom + 20        # last level index label in the group: e.g. -90 for i=0
        classes.append(QgsPalettedRasterRenderer.Class(
            float(i), QColor(*col), f"Layer {i}, ({bottom}) - ({top})"))
    # sip bindings reject a QgsRasterLayer here; create unbound and bind data provider
    renderer = QgsPalettedRasterRenderer(None, 1, classes)
    renderer.setInputBand(1)
    try:
        renderer.setInput(layer.dataProvider())
    except Exception:
        pass
    renderer.setOpacity(0.5)  # 50% opacity, same as the previous renderer path
    layer.setRenderer(renderer)


def build_project(project):
    for l in list(project.mapLayers().values()):
        project.removeMapLayer(l.id())
    project.clear()
    project.setCrs(QgsCoordinateReferenceSystem(PROJECT_CRS))

    if not COUNTY_GPKG.exists():
        raise SystemExit(f"Missing county lines: {COUNTY_GPKG} (run Phase A first)")

    # ---- 98 - OpenTopoMap gray basemap (bottom of panel)
    # NOTE: QGIS XYZ sources do not support the {s} subdomain template, so the
    # URL uses a fixed subdomain "a". Grayscale via raster hueSaturation filter
    # (saturation=-100) so the colored coverage rasters pop on top.
    basemap = QgsRasterLayer(
        "type=xyz&format=image/png&url=https://a.tile.opentopomap.org/{z}/{x}/{y}.png",
        "98 - Gray Basemap",
        "wms",
    )
    if not basemap.isValid():
        raise SystemExit("Failed to create OpenTopoMap basemap layer")
    hf = basemap.hueSaturationFilter()
    hf.setSaturation(-100)
    hf.setOn(True)
    hf.setInvertColors(False)
    basemap.setOpacity(0.33)  # 33% opacity so coverage rasters show through
    project.addMapLayer(basemap, True)

    # ---- 90 - EOC raster
    if EOC_TIF.exists():
        eoc = QgsRasterLayer(str(EOC_TIF), "90 - EOC")
        if not eoc.isValid():
            raise SystemExit(f"Invalid EOC raster: {EOC_TIF}")
        eoc.setOpacity(0.5)
        apply_ramp(eoc, *PALETTES["EOC"])
        project.addMapLayer(eoc, True)
    else:
        print(f"WARNING: EOC raster missing: {EOC_TIF}")

    # ---- 91 - EOC 440 raster (same site, 440 MHz)
    if EOC_440_TIF.exists():
        eoc440 = QgsRasterLayer(str(EOC_440_TIF), "91 - EOC 440")
        if not eoc440.isValid():
            raise SystemExit(f"Invalid EOC 440 raster: {EOC_440_TIF}")
        eoc440.setOpacity(0.5)
        apply_ramp(eoc440, *PALETTES["EOC 440"])
        project.addMapLayer(eoc440, True)
    else:
        print(f"WARNING: EOC 440 raster missing: {EOC_440_TIF}")

    # ---- 80 - repeater rasters (individually toggleable)
    rasters = []
    for label, tif in RASTERS:
        path = OUT_DIR / tif
        if not path.exists():
            print(f"WARNING: repeater raster missing: {path}")
            continue
        r = QgsRasterLayer(str(path), f"80 - {label}")
        if not r.isValid():
            raise SystemExit(f"Invalid raster: {path}")
        r.setOpacity(0.5)
        apply_ramp(r, *PALETTES[label])
        project.addMapLayer(r, True)
        rasters.append(r)

    # ---- 70 - County lines
    ensure_county_3857()
    county = QgsVectorLayer(str(COUNTY_GPKG), "70 - County Lines", "ogr")
    if not county.isValid():
        raise SystemExit(f"Invalid county layer: {COUNTY_GPKG}")

    # outline-only polygon: no fill, thin dark outline ("Outline: Simple line")
    outline = QgsSimpleLineSymbolLayer(QColor(26, 26, 26), 0.3)
    outline.setWidthUnit(Qgis.RenderUnit.Millimeters)
    sym = QgsSymbol.defaultSymbol(Qgis.GeometryType.Polygon)
    sym.deleteSymbolLayer(0)
    sym.appendSymbolLayer(outline)
    county.setRenderer(QgsSingleSymbolRenderer(sym))

    add_labels(
        county, "NAME",
        make_text_format(17, 75, 1.2),  # Sans Serif 17pt weight 75, 1.2mm white buffer
        Qgis.LabelPlacement.OverPoint,
    )
    county.setName("70 - County Lines")
    project.addMapLayer(county, True)

    # ---- 60 - Repeater sites (written to repeater_sites.gpkg so it persists)
    # Sites are stored in EPSG:3857 (the project CRS) so no vector reprojection
    # happens on open; the project CRS is 3857.
    mem = QgsVectorLayer("Point?crs=epsg:3857", "tmp", "memory")
    pr = mem.dataProvider()
    pr.addAttributes([QgsField("NAME", QVariant.String)])
    mem.updateFields()

    proj = QgsCoordinateTransform()
    proj.setSourceCrs(QgsCoordinateReferenceSystem("EPSG:4326"))
    proj.setDestinationCrs(QgsCoordinateReferenceSystem(PROJECT_CRS))

    feats = []
    for name, lat, lon in SITES:
        p = proj.transform(QgsPointXY(lon, lat))
        f = QgsFeature(mem.fields())
        f.setGeometry(QgsGeometry.fromPointXY(p))
        f.setAttributes([name])
        feats.append(f)
    pr.addFeatures(feats)
    mem.updateExtents()

    err, msg = QgsVectorFileWriter.writeAsVectorFormat(
        mem, str(SITES_GPKG), "", QgsCoordinateReferenceSystem(PROJECT_CRS), "GPKG"
    )
    if err:
        raise SystemExit(f"Failed to write site layer: {msg}")

    sites = QgsVectorLayer(str(SITES_GPKG), "60 - Repeater Sites", "ogr")
    if not sites.isValid():
        raise SystemExit(f"Invalid site layer: {SITES_GPKG}")

    svg_path = Path(__file__).resolve().parent / "radio-tower.svg"
    if not svg_path.exists():
        raise SystemExit(f"Missing radio tower SVG: {svg_path}")
    marker = QgsSvgMarkerSymbolLayer(str(svg_path))
    marker.setPath(str(svg_path))
    marker.setSize(10.0)  # mm
    marker.setSizeUnit(Qgis.RenderUnit.Millimeters)
    marker.setFillColor(QColor(127, 29, 29))  # dark red fill
    marker.setStrokeColor(QColor(255, 255, 255))  # white stroke so it pops on gray
    marker.setStrokeWidth(1.0)  # mm
    marker.setStrokeWidthUnit(Qgis.RenderUnit.Millimeters)
    msym = QgsSymbol.defaultSymbol(Qgis.GeometryType.Point)
    msym.deleteSymbolLayer(0)
    msym.appendSymbolLayer(marker)
    sites.setRenderer(QgsSingleSymbolRenderer(msym))

    add_labels(
        sites, "NAME",
        make_text_format(12, 75, 1.2, (255, 0, 0)),  # Sans Serif 12pt weight 75, red, 1.2mm white buffer
        Qgis.LabelPlacement.OverPoint,
    )
    sites.setName("60 - Repeater Sites")
    project.addMapLayer(sites, True)

    # ---- flagship visibility: only basemap + sites + county + South Mtn 143 visible
    keep_visible = {"98 - Gray Basemap", "60 - Repeater Sites",
                    "70 - County Lines", "80 - South Mtn 143"}
    by_id = {l.id(): l for l in project.mapLayers().values()}
    root = project.layerTreeRoot()
    for node in root.findLayers():
        layer = by_id.get(node.layerId())
        if layer is None:
            continue
        node.setItemVisibilityChecked(layer.name() in keep_visible)

    return project, rasters, sites, county


def compute_extent():
    """Union of EOC + repeater rasters + repeater sites + county layer, in EPSG:3857."""
    crs3857 = QgsCoordinateReferenceSystem(PROJECT_CRS)
    rect = None

    def absorb(native_rect, native_crs_str):
        nonlocal rect
        try:
            nat = QgsCoordinateReferenceSystem(native_crs_str)
            t = QgsCoordinateTransform()
            t.setSourceCrs(nat)
            t.setDestinationCrs(crs3857)
            r = t.transformBoundingBox(native_rect)
        except Exception as e:
            print(f"WARNING: extent transform failed ({e}); using native rect")
            r = native_rect
        if rect is None:
            rect = r
        else:
            rect.combineExtentWith(r)  # mutates in place

    for tif in [EOC_TIF, EOC_440_TIF] + [OUT_DIR / t for _, t in RASTERS]:
        if not tif.exists():
            continue
        r = QgsRasterLayer(str(tif), "probe")
        if not r.isValid():
            continue
        absorb(r.extent(), r.crs().authid())

    for name, lat, lon in SITES:
        absorb(
            QgsGeometry.fromPointXY(QgsPointXY(lon, lat)).boundingBox(),
            "EPSG:4326",
        )

    if COUNTY_GPKG.exists():
        cl = QgsVectorLayer(str(COUNTY_GPKG), "probe", "ogr")
        if cl.isValid():
            absorb(cl.extent(), cl.crs().authid())

    if rect is None:
        raise SystemExit("Could not compute project extent")
    return rect


def render_preview(project, extent, output_png):
    width = 2000
    height = max(1, int(width * extent.height() / extent.width()))
    size = QSize(width, height)

    settings = QgsMapSettings()
    root = project.layerTreeRoot()
    layers = []
    for node in root.findLayers():
        if not node.isVisible():
            continue
        lid = node.layerId()
        layer = next((l for l in project.mapLayers().values() if l.id() == lid), None)
        if layer is not None:
            layers.append(layer)
    settings.setLayers(layers)
    settings.setDestinationCrs(project.crs())
    settings.setOutputSize(size)
    settings.setExtent(extent)
    settings.setBackgroundColor(QColor(255, 255, 255))
    settings.setFlag(QgsMapSettings.Flag.DrawLabeling, True)

    job = QgsMapRendererSequentialJob(settings)
    job.start()
    job.waitForFinished()
    errs = job.errors()
    if errs:
        print("Render errors:", errs)
    image = job.renderedImage()
    if image is None or image.isNull():
        raise SystemExit("Render produced no image")
    image.save(str(output_png))
    print(f"Preview rendered: {output_png} ({width}x{height})")


def main():
    init_app()
    project = QgsProject.instance()
    project, rasters, sites, county = build_project(project)

    # ---- default view: zoom to county lines on open, no scale lock, rotation 0
    county_extent = QgsReferencedRectangle(
        county.extent(), QgsCoordinateReferenceSystem(PROJECT_CRS)
    )
    vs = project.viewSettings()
    vs.setDefaultViewExtent(county_extent)
    vs.setUseProjectScales(False)
    vs.setDefaultRotation(0.0)

    # ---- collapse every layer in the legend: layers visible, classification hidden
    for node in project.layerTreeRoot().findLayers():
        try:
            node.setExpanded(False)
        except Exception as e:
            print(f"WARNING: could not collapse node {node.nodeLayerId()}: {e}")

    project.write(str(OUT_QGZ))
    print(f"Project saved: {OUT_QGZ}")

    # ---- reload from disk and verify defaults persist
    reloaded = QgsProject()
    reloaded.read(str(OUT_QGZ))
    lvs = reloaded.viewSettings()
    print("\n--- reload verification (from disk) ---")
    print(f"Default view extent: {lvs.defaultViewExtent().toString()}")
    print(f"Default rotation:   {lvs.defaultRotation()}")
    print(f"Use project scales: {lvs.useProjectScales()}")

    root = reloaded.layerTreeRoot()
    layers_by_id = {l.id(): l for l in reloaded.mapLayers().values()}
    print("\nLayers in reloaded project (top -> bottom):")
    for node in root.findLayers():
        layer = layers_by_id.get(node.layerId())
        if layer is None:
            continue
        ltype = "raster" if layer.type() == 1 else "vector"
        print(f"  {layer.name():44s} type={ltype:6s} opacity={layer.opacity():.2f} "
              f"visible={node.isVisible()} expanded={node.isExpanded()}  crs={layer.crs().authid()}")
        if layer.type() == 1 and hasattr(layer, "renderer") and layer.renderer() is not None:
            r = layer.renderer()
            if hasattr(r, "classes"):
                try:
                    cls = r.classes()
                    if cls:
                        lbl = [c.label for c in cls]
                        print(f"    renderer={type(r).__name__}  classes={len(cls)}  labels=[{lbl[0]} .. {lbl[-1]}]")
                except Exception:
                    pass

    # ---- labels + marker verification from reloaded project
    def layer_by_name(name, src):
        return next((l for l in src.mapLayers().values() if l.name() == name), None)

    for nm, target in [("Repeater Sites", "60 - Repeater Sites"),
                       ("County Lines", "70 - County Lines")]:
        lay = layer_by_name(target, reloaded)
        if lay is None or lay.labeling() is None:
            print(f"{nm}: NO LABELING")
            continue
        st = lay.labeling().settings()
        fmt = st.format()
        buf = fmt.buffer()
        print(f"{nm} labels: textColor={fmt.color().name()}  buffer_enabled={buf.enabled()}  "
              f"buffer_size={buf.size()}mm  size={fmt.size()}pt")

    sites_reloaded = layer_by_name("60 - Repeater Sites", reloaded)
    if sites_reloaded is not None and sites_reloaded.renderer() is not None:
        rl = sites_reloaded.renderer().symbol()
        ml = rl.symbolLayers()[0]
        print(f"Repeater Sites marker layer: {ml.type()}  path={getattr(ml, 'path', lambda: 'n/a')()}")

    print(f"\nRasters present: {len(rasters)} / {len(RASTERS)}")
    print(f"Sites present:  {sites.featureCount()} / {len(SITES)}")

    render_preview(project, compute_extent(), PREVIEW_PNG)
    print(f"\nPreview timestamp: {os.path.getmtime(PREVIEW_PNG)}")


if __name__ == "__main__":
    main()
