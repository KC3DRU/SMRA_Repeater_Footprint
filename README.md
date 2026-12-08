<p align="center">
  <img src="smra_logo.png" width="320" alt="SMRA — South Mountain Radio Amateurs">
</p>

<h1 align="center">SMRA Repeater Footprints</h1>

<p align="center">
  <strong>RF coverage maps for the South Mountain Radio Amateurs (SMRA · N3TWT.org)</strong><br>
  <em>Built with the Signal Server propagation simulator and rendered in QGIS —<br>
  printable, CalTopo-ready, and flagship-first on open.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/callsign-KC3DRU-0a3a8c?style=for-the-badge" alt="KC3DRU">
  <img src="https://img.shields.io/badge/signal%20server-4.0%20%C2%B7%20ITM%5FR-orange?style=for-the-badge" alt="Signal Server 4.0">
  <img src="https://img.shields.io/badge/QGIS-3.44-4cba3a?style=for-the-badge" alt="QGIS 3.44">
  <img src="https://img.shields.io/badge/CalTopo-ready-5f2a86?style=for-the-badge" alt="CalTopo ready">
  <img src="https://img.shields.io/badge/license-GPL--2.0-red?style=for-the-badge" alt="GPL-2.0">
</p>

---

## 🗺️ The big picture

Seven coverage rasters — **Lambs Gap 443 · 3 Squares Hollow 146/444 · South Mtn 143/440 · EOC 146/440** —
computed with the Signal Server propagation simulator over the 8-county SMRA service area
(Adams · Cumberland · Dauphin · Franklin · Juniata · Lancaster · Perry · York).
Each map is a **single-hue stepped ramp** (pale = weak, dark = strong) on a grayscale OpenTopo background,
laid out over county lines and red-marker towers.

<p align="center">
  <img src="docs/hero-preview.png" alt="Flagship: South Mtn 143 MHz coverage" width="100%">
</p>

<p align="center"><em>Flagship map: South Mtn 143 MHz · red ramp · live in <code>SMRA_Repeaters.qgz</code></em></p>

---

## ⚡ What's inside

| Artifact | What it gives you |
|----------|-------------------|
| `SMRA_Repeaters.qgz` | Interactive map: flagship South Mtn 143 on open, other rasters one toggle away — 4-class stepped ramps, radio-tower markers, grayscale basemap |
| `SMRA_Repeaters/SMRA_Repeater_Coverage_Report.pdf` | US Letter landscape print report: cover, Methodology, full software spec, one page per site × frequency |
| `CalTopo_exports/` | 7 RGBA GeoTIFFs (auto-align Map Sheets) + `Repeater_Sites.geojson` (4 named sites) + `County_Lines.geojson` (8 counties) for CalTopo import |
| `SMRA_Repeaters/` | Source rasters (RGB), intensity rasters (uint8 class index), `.dcf` palettes, repeater sites, county lines |
| `docs/REDO_INSTRUCTIONS.md` | Provenance: every command, every site, DEM/CRS details, honest caveats |

---

## 🚀 Quick start

```bash
# 1. Run the projections (see docs/REDO_INSTRUCTIONS.md for the full per-site commands)
./run_signal.sh -lat 40.30553 -lon -77.006999 -f 440 -txh 140 -erp 100 -rxh 6 -o SMRA_Repeaters/LambsGap_440
# ... (run the other 6 in the same style)

# 2. Class-index intensity rasters (decodes each RGB tif via its .dcf palette)
python3 QGIS_scripts/build_intensity_rasters.py

# 3. The QGIS project (headless, no UI needed)
QT_QPA_PLATFORM=offscreen python3 QGIS_scripts/build_qgis.py

# 4. Open SMRA_Repeaters.qgz — flagship South Mtn 143 is on by default

# 5. Print report (US Letter landscape, one page per combo)
python3 QGIS_scripts/build_report.py

# 6. CalTopo export files (GeoTIFFs + sites GeoJSON)
python3 QGIS_scripts/export_caltopo.py
```

---

## 📡 The antennas

| Site | Base freq | ERP | Height | Rx height | Status |
|------|-----------|-----|--------|-----------|--------|
| **Lambs Gap** | **443 MHz** | 100 W | 140 ft | 6 ft | ✅ simulated 440 MHz (443 shown on reports) |
| **3 Squares Hollow** | 146 / **444 MHz** | 100 W | 100 ft | 6 ft | ✅ 146 / simulated 440 MHz (444 shown on reports) |
| **South Mtn** *(flagship)* | 143 / **440 MHz** | 100 W | 126 ft | 6 ft | ✅ 143 / 440 (base = simulated) |
| **EOC 2M Tower** | 146 / **440 MHz** | 50 W | 100 ft | 6 ft | ✅ 146 / 440 (base = simulated) |

> **Base 70 cm frequencies are 443 MHz (Lambs Gap) and 444 MHz (3 Squares Hollow).**
> The 70 cm rasters were simulated at 440 MHz to compare 70 cm vs 2 M propagation — the 443/444
> figures appear on the reports, in the layer names and in the table above. South Mtn and EOC are
> genuinely 440 MHz.

---

## 🎨 How the ramps work

The 16-entry `.dcf` palette is non-monotonic in every single channel, so the rasters are **not**
decoded by color channel. Instead:

```
RGB raster ──nearest .dcf color──▶ dBm ──intensity=(dBm+150)/150──▶ 4-class uint8 index
                                                            ▲
                                        255 (no coverage) → class 255 = transparent
```

- 4 classes, **30 dB per class** (each group of 3 × 10 dB bands)
- class 0 pale = weak · class 3 dark = strong · 255 = no coverage
- class color = the **middle** color of its 3-class grouping
- anything below **-110 dBm** is cleared (nothing an HT/mobile can hear)

| Site | Hue | Ramp (pale → dark) |
|------|-----|---------------------|
| Lambs Gap | Blue | `#eaf3ff` → `#0a3a8c` |
| 3 Squares Hollow | Orange | `#fff2e3` → `#d64e00` |
| South Mtn (flagship) | Red | `#ffe5e1` → `#b81919` |
| EOC | Purple | `#f2e9fb` → `#5f2a86` |

The same stepped drawing discipline drives both the QGIS project (`QgsPalettedRasterRenderer`) and
the CalTopo GeoTIFF exports (`export_caltopo.py`, RGBA, alpha 0 on nodata). The CalTopo GeoTIFFs are
warped to **EPSG:3857** (CalTopo's Map Sheet importer requires it) and re-validated after each run;
the sites GeoJSON carries a `title` property (the field CalTopo uses for labels) alongside `name`.

### Importing into CalTopo

Two different flows — the TIFFs must go through **Map Sheets**, not the **Import** button on the
Map Objects side bar (that one only accepts GPX/KML/GeoJSON, and a TIFF there gives
*"Sorry, no importable features were found."*).

1. **Rasters** — in CalTopo: `+ Add` → **Map Sheet** → pick a `*_propagation.tif` → name it →
   Save. The file carries real geo-info (EPSG:3857, RGBA, alpha 0 on nodata), so it should align
   automatically. A TIFF that really doesn't align after the upload is a bug report to CalTopo
   (`help@caltopo.com`), not something to "fix" by re-exporting.
2. **Sites** — `Import` (Map Objects side bar) → pick `Repeater_Sites.geojson`. The `title`
   property supplies the labels; the 4 markers land in the Marker folder.
3. **County lines** — `Import` → pick `County_Lines.geojson`. One LineString per county,
   `title` = "<Name> County", closed rings (first == last point), EPSG:4326.


---

## 📁 Repo layout

```
.
├── run_signal.sh              # signalserver wrapper (+ gdal_translate → GeoTIFF)
├── SMRA_Repeaters.qgz         # the map project (committed, headless-built)
├── QGIS_scripts/              # qgis build, intensity build, report build, caltopo export
├── QGIS_Maps/                 # spare projects (untracked)
├── CalTopo_exports/           # 7 propagation GeoTIFFs + sites GeoJSON (gitignored)
├── SMRA_Repeaters/            # rasters, .dcf palettes, county lines, sites (gitignored)
├── docs/                      # REDO guide + README's hero image
├── data/                      # DEM / auxiliary data (gitignored)
└── briefs/                    # phase briefs that drove the build
```

---

## 🔍 How it was built

| Layer | What it is |
|-------|-----------|
| 98 - Gray Basemap | OpenTopoMap XYZ tiles, raster grayscale filter, 20% opacity |
| 91/90 - EOC 440 / EOC 146 | Purple ramp, 50% opacity, hidden on open |
| 80 - Lambs Gap 443 / 3 Squares Hollow 146 / 3 Squares Hollow 444 / South Mtn 143 / South Mtn 440 | Stepped ramps (blue/orange/red), 50% opacity, individually toggleable; hidden except South Mtn 143 |
| 70 - County Lines | 8 PA counties, outline only, 17pt labels |
| 60 - Repeater Sites | Radio-tower marker (red), 12pt red labels, 1.2 mm white halo |

Provenance: Signal Server **v4.0** (master `7f6242a`) · ITM_LR · farmland · `-res 3600` (3600 px/deg, ~25–31 m/px) · EPSG:4326 · 240 SRTM-3 .sdf tiles (~9 GB) · demFiles/.

---

## 🤝 Credits & license

- **Callsign** KC3DRU · **SMRA** — South Mountain Radio Amateurs ([N3TWT.org](https://n3twt.org))
- **Map**: QGIS 3.44 rendered via PyQGIS ([Open Topo](https://opentopomap.org/) · [OpenStreetMap](https://www.openstreetmap.org/) tiles)
- **Simulator**: Signal Server (GPLv2) — derived from the CloudRF Signal Server project (forked from SPLAT!)
- **Report & build**: [Pi.dev](https://pi.dev) · [Inkling-2-Mini](https://pi.dev) · QGIS `3.44`
- **Not affiliated** with or endorsed by SMRA or any repeater owner. Signal Server output accuracy depends on DEM/clutter quality.

- 📍 `https://github.com/KC3DRU/SMRA_Repeater_Footprint.git`
