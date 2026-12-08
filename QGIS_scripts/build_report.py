#!/usr/bin/env python3
"""Build the SMRA Repeater Coverage report (US Letter, 11 x 8.5 in landscape) in QGIS.

Pages (US Letter landscape, 11 in wide x 8.5 in high):
  page 1 - cover (title, callsign, date, repo URL)
  page 2 - Methodology (what this report is, layers, classes & levels)
  page 3 - Propagation Modeling & Software
  pages 4-10 - one page per repeater/freq combination (map zooms to contain the 8 counties)

Base 70 cm frequencies (443/444/440/440) are shown on every combo page. The rendered rasters
are the 440 MHz simulations (labels/reports show the actual operating frequencies).

Report pages show county lines + propagation rasters only — no basemap — for maximum contrast.

Run from repo root:  python3 QGIS_scripts/build_report.py
"""
import os
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT_DIR = REPO / "SMRA_Repeaters"
OUT_PDF = OUT_DIR / "SMRA_Repeater_Coverage_Report.pdf"
QGZ = REPO / "SMRA_Repeaters.qgz"

CALLSIGN = "KC3DRU"
REPORT_DATE = date.today().isoformat()
REPO_URL = "https://github.com/KC3DRU/SMRA_Repeater_Footprint.git"
PI_URL = "https://pi.dev"

COVER_TITLE = "SMRA Repeater Coverage"
COVER_SUBTITLE = "South Mountain Radio Amateurs · N3TWT.org"

# US Letter landscape (11 in wide x 8.5 in high).
PAGE_W_IN, PAGE_H_IN = 11.0, 8.5

COMBOS = [
    ("Lambs Gap — 443 MHz",        "80 - Lambs Gap 443",        40.30553,  -77.006999,  443, 100, 140, 6, "Lambs Gap"),
    ("3 Squares Hollow — 146 MHz", "80 - 3 Squares Hollow 146", 40.2215091, -77.5326261,  146, 100, 100, 6, "3 Squares Hollow"),
    ("3 Squares Hollow — 444 MHz", "80 - 3 Squares Hollow 444", 40.2215091, -77.5326261,  444, 100, 100, 6, "3 Squares Hollow"),
    ("South Mtn — 143 MHz",        "80 - South Mtn 143",        40.078253,  -77.223957,  143, 100, 126, 6, "South Mtn"),
    ("South Mtn — 440 MHz",        "80 - South Mtn 440",        40.078253,  -77.223957,  440, 100, 126, 6, "South Mtn"),
    ("EOC — 146 MHz",              "90 - EOC",                  40.212942,  -77.159674,  146,  50, 100, 6, "EOC (ref)"),
    ("EOC — 440 MHz",              "91 - EOC 440",              40.212942,  -77.159674,  440,  50, 100, 6, "EOC (ref)"),
]

PALETTES = {
    "Lambs Gap":     ("#eaf3ff", "#0a3a8c"),
    "3 Squares Hollow": ("#fff2e3", "#d64e00"),
    "South Mtn":     ("#ffe5e1", "#b81919"),
    "EOC (ref)":     ("#f2e9fb", "#5f2a86"),
}

LAYER_CLASS_BOUNDS = [("-110", "-90"), ("-80", "-60"), ("-50", "-30"), ("-20", "0")]

H_TEXT_COLOR = (26, 26, 26)
BODY_COLOR = (50, 50, 50)
META_COLOR = (90, 90, 90)


def _hex_rgb(c):
    c = c.lstrip("#")
    return [int(c[i:i+2], 16) for i in (0, 2, 4)]


def class_colors(pale_hex, dark_hex):
    pale = _hex_rgb(pale_hex)
    dark = _hex_rgb(dark_hex)
    cols = []
    for k in range(4):
        t = (3 * k + 1) / 11.0
        cols.append(tuple(int(round(pale[j] + (dark[j] - pale[j]) * t)) for j in range(3)))
    return cols


def _new_page(layout, page_w_in, page_h_in):
    from qgis.core import QgsLayoutItemPage, QgsLayoutSize, Qgis
    page = QgsLayoutItemPage.create(layout)
    page.setPageSize(QgsLayoutSize(page_w_in, page_h_in, Qgis.LayoutUnit.Inches))
    return page


def main():
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from qgis.core import QgsApplication
    APP = QgsApplication([], False)
    APP.initQgis()
    from qgis.core import (
        QgsProject, QgsPrintLayout, QgsLayoutItemPage, QgsLayoutSize, QgsLayoutPoint,
        QgsLayoutItemLabel, QgsLayoutItemMap, QgsLayoutItemPicture, QgsLayoutExporter, Qgis,
    )
    from qgis.PyQt.QtCore import Qt, QPointF, QSize
    from qgis.PyQt.QtGui import QFont, QColor

    # ---------- project ----------
    proj = QgsProject()
    proj.read(str(QGZ))
    print(f"Loaded project: {QGZ.name}")
    layers = {l.name(): l for l in proj.mapLayers().values()}
    if "70 - County Lines" not in layers:
        raise SystemExit("Missing county lines in project")
    extent = proj.viewSettings().defaultViewExtent()

    # ---------- layout ----------
    layout = QgsPrintLayout(proj)
    layout.setName(COVER_TITLE)
    layout.setUnits(Qgis.LayoutUnit.Millimeters)
    n_pages = 3 + len(COMBOS)
    for _ in range(n_pages):
        layout.pageCollection().addPage(_new_page(layout, PAGE_W_IN, PAGE_H_IN))

    pc = layout.pageCollection()
    MM_PER_IN = 25.4
    page_w_mm = PAGE_W_IN * MM_PER_IN
    page_h_mm = PAGE_H_IN * MM_PER_IN

    def scene_of(page_idx, x_mm, y_mm):
        pos = pc.pagePositionToLayoutPosition(
            page_idx, QgsLayoutPoint(x_mm, y_mm, Qgis.LayoutUnit.Millimeters))
        return QPointF(pos.x(), pos.y())

    def add_text(page_idx, text, x, y, w, h, size=10, bold=False,
                 color=H_TEXT_COLOR, align=Qt.AlignLeft, v_align=Qt.AlignTop,
                 font="Sans Serif"):
        lbl = QgsLayoutItemLabel.create(layout)
        lbl.setText(text)
        lbl.setFixedSize(QgsLayoutSize(w, h, Qgis.LayoutUnit.Millimeters))
        lbl.setPos(scene_of(page_idx, x, y))
        f = QFont(font, size)
        f.setBold(bold)
        lbl.setFont(f)
        lbl.setFontColor(QColor(*color))
        lbl.setHAlign(align)
        lbl.setVAlign(v_align)
        lbl.setMargin(0)
        layout.addItem(lbl)

    def add_map(page_idx, layer_names, x, y, w, h):
        m = QgsLayoutItemMap.create(layout)
        m.setFixedSize(QgsLayoutSize(w, h, Qgis.LayoutUnit.Millimeters))
        m.setPos(scene_of(page_idx, x, y))
        m.setExtent(extent)
        m.setKeepLayerSet(True)
        lay_list = []
        for n in layer_names:
            l = layers[n]
            # printing: full-opacity coverage so classes stay readable on white
            if l.type() == l.RasterLayer:
                l.setOpacity(1.0)
            lay_list.append(l)
        m.setLayers(lay_list)
        layout.addItem(m)

    def footer(page_idx):
        add_text(page_idx,
                 f"{CALLSIGN} · {REPORT_DATE} · Generated in QGIS orchestrated by Pi.Dev using the local LLM Inkling-2-Mini",
                 10, page_h_mm - 9.5, page_w_mm - 20, 5,
                 size=10, color=META_COLOR, align=Qt.AlignCenter)

    # ---------- page 1: cover ----------
    LOGO = REPO / "smra_logo.png"
    logo_w = 74.0
    logo_h = logo_w * 188.0 / 408.0
    logo_x = (page_w_mm - logo_w) / 2.0
    logo = QgsLayoutItemPicture.create(layout)
    logo.setPicturePath(str(LOGO))
    logo.setFixedSize(QgsLayoutSize(logo_w, logo_h, Qgis.LayoutUnit.Millimeters))
    logo.setPos(scene_of(0, logo_x, 8))
    layout.addItem(logo)

    add_text(0, COVER_TITLE, 10, 48, page_w_mm - 20, 22, size=32, bold=True,
             color=H_TEXT_COLOR, align=Qt.AlignCenter)
    add_text(0, COVER_SUBTITLE, 10, 74, page_w_mm - 20, 10, size=13,
             color=META_COLOR, align=Qt.AlignCenter)
    add_text(0, f"Prepared by {CALLSIGN}   ·   {REPORT_DATE}", 10, 93, page_w_mm - 20, 12,
             size=15, bold=True, color=H_TEXT_COLOR, align=Qt.AlignCenter)
    add_text(0, f"Public repository:\n{REPO_URL}", 10, 111, page_w_mm - 20, 14,
             size=12, color=(60, 90, 140), align=Qt.AlignCenter)
    add_text(0,
             "Coverage maps for the South Mountain Radio Amateurs repeater sites,\n"
             "computed with the Signal Server propagation simulator and rendered in QGIS.",
             10, 132, page_w_mm - 20, 20, size=12, color=BODY_COLOR, align=Qt.AlignCenter)
    footer(0)

    # ---------- page 2: Methodology ----------
    add_text(1, "Methodology", 10, 8, page_w_mm - 20, 13, size=24, bold=True)

    add_text(1, "What this report is", 10, 30, 170, 8, size=14, bold=True)
    add_text(1,
             "This report shows propagation-model predictions for the South Mountain Radio Amateurs repeater sites. "
             "Signal Server computed per-site, per-frequency coverage; QGIS renders it as a layered map. "
             "One page per site × frequency combination shows the coverage zoomed to contain the 8 PA counties.",
             10, 39, page_w_mm - 20, 16, size=12, color=BODY_COLOR)

    add_text(1, "Layers", 10, 63, 170, 8, size=14, bold=True)
    add_text(1,
             "60 - Repeater Sites — 3 points; red 12pt labels with white halo, radio-tower marker.\n"
             "70 - County Lines — 8 PA counties (outline), 17pt bold labels, white halo.\n"
             "80 - Coverage rasters — per-site single-hue stepped ramps over decoded dBm classes (blue = Lambs Gap, orange = 3 Squares Hollow, red = South Mtn).\n"
             "90 - EOC / 91 - EOC 440 — EOC reference rasters (purple ramp, hidden on open).\n"
             "Report pages show county lines and the propagation raster only — no basemap — for maximum contrast.",
             10, 71, page_w_mm - 20, 46, size=12, color=BODY_COLOR)

    add_text(1, "Classes & levels", 10, 126, 170, 8, size=14, bold=True)
    add_text(1,
             "4 stepped classes; each class groups three 10 dB bands (30 dB per class). Darker = stronger.\n"
             "Class 0 — Layer 0, (-110) - (-90)  (palest)  true dBm ≈ [-110, -80)\n"
             "Class 1 — Layer 1, (-80) - (-60)             true dBm ≈ [-80, -50)\n"
             "Class 2 — Layer 2, (-50) - (-30)             true dBm ≈ [-50, -20)\n"
             "Class 3 — Layer 3, (-20) - (0)   (darkest)  true dBm ≈ [-20, +10)\n"
             "Pixels below -110 dBm are cleared to no coverage; white = no coverage.\n"
             "Each class color is the middle color of its 3-band grouping. See the strip on each map page for swatches.",
             10, 134, page_w_mm - 20, 46, size=12, color=BODY_COLOR)

    footer(1)

    # ---------- page 3: Propagation Modeling & Software ----------
    add_text(2, "Propagation Modeling & Software", 10, 10, page_w_mm - 20, 13, size=24, bold=True)
    add_text(2, "Signal Server v4.0 (master 7f6242a), built from this repo.",
             10, 30, page_w_mm - 20, 9, size=14, bold=True)
    add_text(2,
             "Base 70 cm frequencies: Lambs Gap 443 MHz, 3 Squares Hollow 444 MHz, South Mtn 440 MHz, EOC 440 MHz.\n"
             "Labels and report pages use these base frequencies; the 70 cm rasters were simulated at 440 MHz (a 70 cm vs 2 M comparison).\n"
             "Model: ITM_LR (default) — farmland, dielectric ε = 15.0, ground σ = 0.005 S/m. dBm output mode; ERP in watts. -R 45.\n"
             "Resolution: -res 3600 (3600 pixels per degree — ~25–31 m per pixel at the sites' latitude).\n"
             "Wrapper: ./run_signal.sh — signalserver → .ppm → gdal_translate → GeoTIFF (EPSG:4326).\n"
             "Class-index builder: QGIS_scripts/build_intensity_rasters.py — nearest-.dcf palette decode → 4 classes (0..3) → single-band uint8 (255 = no coverage).\n"
             "QGIS 3.44.7 (PyQGIS) builds the project + report (QGIS_scripts/build_qgis.py, QGIS_scripts/build_report.py).\n"
             "DEM: demFiles/ — 240 ASCII .sdf tiles (~9.0 GB), SRTM-3 3-arc-second elevation (srtm2sdf/usgs2sdf).\n"
             "County boundaries: smra_coverage project data (pa_counties) — 8-county GEOID subset.\n"
             "LLM: Inkling-2-Mini (local), orchestrated on Pi.Dev — https://pi.dev.\n"
             f"Repo: {REPO_URL}",
             10, 46, page_w_mm - 20, 90, size=13, color=BODY_COLOR)
    footer(2)

    # ---------- combo pages ----------
    for idx, (title, ra_layer, lat, lon, freq, erp, txh, rxh, site) in enumerate(COMBOS):
        page_idx = 3 + idx
        add_text(page_idx, title, 10, 6, page_w_mm - 20, 10, size=16, bold=True)
        add_text(page_idx,
                 f"{site}   ·   {freq} MHz   ·   {lat:.6f}, {lon:.6f}   ·   ERP {erp} W   ·   txh {txh} ft   ·   rxh {rxh} ft",
                 10, 17.5, page_w_mm - 20, 5, size=10, color=META_COLOR)

        # map frame aspect matches the county extent, so the full 8-county map is visible
        COUNTY_ASPECT = 247.8 / 141.9
        map_w = page_w_mm - 20
        map_h = map_w / COUNTY_ASPECT
        add_map(page_idx, ["60 - Repeater Sites", "70 - County Lines", ra_layer],
                10, 24, map_w, map_h)

        # class strip (compact)
        strip_y = 24 + map_h + 3.5
        add_text(page_idx, "CLASSES:", 10, strip_y, 26, 8, size=10, bold=True)
        pale_hex, dark_hex = PALETTES[site]
        cols = class_colors(pale_hex, dark_hex)
        for k in range(4):
            lx = 40 + k * 58
            lbl = QgsLayoutItemLabel.create(layout)
            lbl.setText("■")
            lbl.setFixedSize(QgsLayoutSize(5.5, 5.5, Qgis.LayoutUnit.Millimeters))
            lbl.setPos(scene_of(page_idx, lx, strip_y + 0.9))
            lbl.setFont(QFont("Sans Serif", 10, QFont.Bold))
            lbl.setFontColor(QColor(*cols[k]))
            layout.addItem(lbl)
            add_text(page_idx, f"Layer {k}\n({LAYER_CLASS_BOUNDS[k][0]}) - ({LAYER_CLASS_BOUNDS[k][1]})",
                     lx + 7, strip_y, 48, 10.5, size=10, color=BODY_COLOR)

        add_text(page_idx,
                 "Dark = strong, pale = weak. White = no coverage. Below -110 dBm cleared.",
                 10, strip_y + 21.5, page_w_mm - 20, 5, size=10, color=META_COLOR, align=Qt.AlignCenter)

        footer(page_idx)

    # ---------- export ----------
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Exporting PDF: {OUT_PDF}")
    exporter = QgsLayoutExporter(layout)
    settings = QgsLayoutExporter.PdfExportSettings()
    settings.dpi = 150
    settings.rasterizeWholeImage = False
    settings.forceVectorOutput = True
    from qgis.core import Qgis as _Qgis
    settings.textRenderFormat = _Qgis.TextRenderFormat.AlwaysText
    result = exporter.exportToPdf(str(OUT_PDF), settings)
    print("export result:", result, "(Success=0)")
    if result != 0:
        print("errorMessage:", exporter.errorMessage())
        print("errorFile:", exporter.errorFile())
    if OUT_PDF.exists():
        print(f"report written: {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")
    else:
        raise SystemExit("PDF export produced no file")


if __name__ == "__main__":
    main()
