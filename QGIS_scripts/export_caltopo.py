#!/usr/bin/env python3
"""Export CalTopo-ready RGBA GeoTIFFs + repeater sites GeoJSON.

Reads the 7 *_intensity.tif rasters in SMRA_Repeaters/ and writes:
  - CalTopo_exports/<stem>_propagation.tif (RGBA, stepped ramp, alpha=0 for nodata)
  - CalTopo_exports/Repeater_Sites.geojson (4 site features)
"""

import hashlib
import json
import os
import subprocess
import sys
from osgeo import gdal, ogr, osr

import numpy as np

gdal.UseExceptions()

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(REPO, "SMRA_Repeaters")
OUT_DIR = os.path.join(REPO, "CalTopo_exports")

# label (caltopo name suffix), file stem, source file, palette (class 0..3 -> RGB)
SOURCES = [
    ("Lambs Gap 443", "LambsGap_440", "LambsGap_440_intensity.tif",
     [(214, 226, 245), (153, 176, 213), (91, 126, 182), (30, 76, 151)]),
    ("3 Squares Hollow 146", "3SquaresHollow_146", "3SquaresHollow_146_intensity.tif",
     [(251, 227, 206), (240, 184, 144), (229, 140, 83), (218, 88, 21)]),
    ("3 Squares Hollow 444", "3SquaresHollow_440", "3SquaresHollow_440_intensity.tif",
     [(251, 227, 206), (240, 184, 144), (229, 140, 83), (218, 88, 21)]),
    ("South Mtn 143", "SouthMtn_143", "SouthMtn_143_intensity.tif",
     [(248, 210, 206), (231, 161, 159), (214, 111, 109), (197, 62, 61)]),
    ("South Mtn 440", "SouthMtn_440", "SouthMtn_440_intensity.tif",
     [(248, 210, 206), (231, 161, 159), (214, 111, 109), (197, 62, 61)]),
    ("EOC 146", "EOC_146", "EOC_intensity.tif",
     [(229, 216, 240), (190, 166, 210), (152, 115, 179), (110, 64, 148)]),
    ("EOC 440", "EOC_440", "EOC_440_intensity.tif",
     [(229, 216, 240), (190, 166, 210), (152, 115, 179), (110, 64, 148)]),
]

SITES = [
    {"name": "Lambs Gap", "lon": -77.006999, "lat": 40.30553, "type": "Repeater",
     "freqs": "440", "erp_w": 100, "txh_ft": 140, "rxh_ft": 6},
    {"name": "3 Squares Hollow", "lon": -77.5326261, "lat": 40.2215091, "type": "Repeater",
     "freqs": "146, 440", "erp_w": 100, "txh_ft": 100, "rxh_ft": 6},
    {"name": "South Mtn", "lon": -77.223957, "lat": 40.078253, "type": "Repeater",
     "freqs": "143, 440", "erp_w": 100, "txh_ft": 126, "rxh_ft": 6},
    {"name": "EOC 2M Tower", "lon": -77.159674, "lat": 40.212942, "type": "EOC",
     "freqs": "146, 440", "erp_w": 50, "txh_ft": 100, "rxh_ft": 6},
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def export_tif(label, stem, src_name, palette):
    src_path = os.path.join(SRC_DIR, src_name)
    out_path = os.path.join(OUT_DIR, f"{stem}_propagation.tif")

    src = gdal.Open(src_path)
    if src is None:
        raise RuntimeError(f"cannot open {src_path}")
    w, h = src.RasterXSize, src.RasterYSize
    geo = src.GetGeoTransform()
    proj = src.GetProjection()
    band = src.GetRasterBand(1)
    data = band.ReadAsArray()  # uint8, h x w
    nodata = band.GetNoDataValue()
    if nodata is None:
        nodata = 255

    nodata_mask = (data == nodata)
    rgb = np.zeros((h, w, 3), dtype=np.uint8)
    for cls in range(4):
        mask = data == cls
        rgb[mask, 0] = palette[cls][0]
        rgb[mask, 1] = palette[cls][1]
        rgb[mask, 2] = palette[cls][2]
    alpha = np.where(nodata_mask, 0, 255).astype(np.uint8)

    driver = gdal.GetDriverByName("GTiff")
    out = driver.Create(out_path, w, h, 4, gdal.GDT_Byte,
                        options=["COMPRESS=DEFLATE", "TILED=YES",
                                 "BLOCKXSIZE=256", "BLOCKYSIZE=256"])
    out.SetGeoTransform(geo)
    out.SetProjection(proj)
    # copy useful metadata
    src_meta = src.GetMetadata() or {}
    for k in src_meta:
        out.SetMetadataItem(k, src_meta[k])
    out.GetRasterBand(1).WriteArray(rgb[:, :, 0])
    out.GetRasterBand(2).WriteArray(rgb[:, :, 1])
    out.GetRasterBand(3).WriteArray(rgb[:, :, 2])
    out.GetRasterBand(4).WriteArray(alpha)
    out.FlushCache()
    out = None

    # --- reproject to EPSG:3857 for CalTopo's Map Sheet importer ---
    warp_tmp = out_path + ".4326.tif"
    os.replace(out_path, warp_tmp)
    subprocess.run(
        ["gdalwarp", "-q", "-t_srs", "EPSG:3857", "-r", "near",
         "-co", "COMPRESS=DEFLATE", "-co", "TILED=YES",
         "-co", "BLOCKXSIZE=256", "-co", "BLOCKYSIZE=256",
         warp_tmp, out_path],
        check=True,
    )
    os.unlink(warp_tmp)

    # --- validate / re-read ---
    out_r = gdal.Open(out_path)
    raster_w, raster_h = out_r.RasterXSize, out_r.RasterYSize
    srs_wkt = out_r.GetSpatialRef()
    try:
        auth = srs_wkt.GetAuthorityCode(None)
    except Exception:
        auth = None
    srs_str = srs_wkt.ExportToWkt() if srs_wkt is not None else ""
    if auth is None:
        auth = "3857" if "3857" in srs_str else None
    auth_ok = auth in ("3857", "EPSG:3857")
    b1, b2, b3, b4 = (out_r.GetRasterBand(i).ReadAsArray() for i in (1, 2, 3, 4))
    alpha_out = b4
    n_nodata_out = int((alpha_out == 0).sum())
    nodata_frac_out = n_nodata_out / (raster_w * raster_h)
    # warp only re-rasterizes; expect almost the same transparent fraction
    nodata_frac_src = float(nodata_mask.sum()) / (w * h)
    nodata_pct = 100.0 * nodata_frac_src

    size_mb = os.path.getsize(out_path) / (1024 * 1024)
    sha = sha256_file(out_path)

    checks = {
        "authid==EPSG:3857": auth_ok,
        "band count == 4": out_r.RasterCount == 4,
        "size > 0": os.path.getsize(out_path) > 10000,
        "size < 40MB": size_mb < 40.0,
        "nodata frac approx (+-5)": abs(nodata_frac_out - nodata_frac_src) < 0.05,
    }
    all_ok = all(checks.values())
    print(f"[{label}] -> {os.path.basename(out_path)} (EPSG:3857)")
    print(f"  sha256: {sha}")
    print(f"  size_mb: {size_mb:.2f}  nodata %: {nodata_pct:.2f}  out/src: {nodata_frac_out:.3f} (was {nodata_frac_src:.3f})")
    for k, v in checks.items():
        print(f"  {'PASS' if v else 'FAIL'}  {k}")
    print(f"  => {'PASS' if all_ok else 'FAIL'}")
    return {"label": label, "path": out_path, "sha256": sha,
            "size_mb": size_mb, "nodata_pct": nodata_pct, "all_ok": all_ok}


def export_geojson():
    features = []
    for s in SITES:
        props = {
            "title": s["name"],  # CalTopo reads "title" for map-object labels
            "name": s["name"],
            "type": s["type"],
            "freqs": s["freqs"],
            "erp_w": s["erp_w"],
            "txh_ft": s["txh_ft"],
            "rxh_ft": s["rxh_ft"],
            "lat": round(s["lat"], 6),
            "lon": round(s["lon"], 6),
        }
        feat = {
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [s["lon"], s["lat"]]},
            "properties": props,
        }
        features.append(feat)

    fc = {"type": "FeatureCollection", "name": "Repeater Sites",
          "crs": {"type": "name", "properties": {"name": "EPSG:4326"}},
          "features": features}
    out_path = os.path.join(OUT_DIR, "Repeater_Sites.geojson")
    with open(out_path, "w") as f:
        json.dump(fc, f, indent=2)

    with open(out_path) as f:
        parsed = json.load(f)

    print(f"[GeoJSON] {os.path.basename(out_path)}")
    print(f"  sha256: {sha256_file(out_path)}")
    print(f"  features: {len(parsed['features'])} (type={parsed['type']})")
    ok = True
    for feat in parsed["features"]:
        g = feat["geometry"]
        p = feat["properties"]
        lon, lat = g["coordinates"]
        checks = [
            g["type"] == "Point",
            len(g["coordinates"]) == 2,
            p["name"] in [s["name"] for s in SITES],
            p["title"] == p["name"],
            p["type"] in ("Repeater", "EOC"),
            abs(lon - p["lon"]) < 1e-6 and abs(lat - p["lat"]) < 1e-6,
            -180 <= lon <= 180 and -90 <= lat <= 90,
        ]
        status = "PASS" if all(checks) else "FAIL"
        if not all(checks):
            ok = False
        print(f"  {status}  {p['name']:<20} type={p['type']:<9} freqs={p['freqs']:<11} erp={p['erp_w']}W txh={p['txh_ft']}ft rxh={p['rxh_ft']}ft  ({lon:.6f}, {lat:.6f})")
    print(f"  => {'PASS' if ok else 'FAIL'}")
    return {"path": out_path, "sha256": sha256_file(out_path), "all_ok": ok}




def export_county_lines():
    src = os.path.join(SRC_DIR, "county_lines.gpkg")
    out_path = os.path.join(OUT_DIR, "County_Lines.geojson")
    tmp_path = out_path + ".raw.geojson"

    # ogr2ogr performs the 3857->4326 reprojection correctly (the in-process
    # CoordinateTransformation in this GDAL build returns swapped coordinates).
    subprocess.run(
        ["ogr2ogr", "-q", "-f", "GeoJSON", "-t_srs", "EPSG:4326", tmp_path, src, "county_lines"],
        check=True,
    )
    with open(tmp_path) as f:
        raw = json.load(f)
    os.unlink(tmp_path)

    expected = {"42001", "42041", "42043", "42055", "42067", "42071", "42099", "42133"}
    features = []
    seen = set()
    for rf in raw["features"]:
        props = rf.get("properties") or {}
        name = props.get("NAME") or ""
        geoid = str(props.get("GEOID") or "")
        seen.add(geoid)
        geom = rf["geometry"]
        rings = []
        if geom["type"] == "MultiPolygon":
            for part in geom["coordinates"]:
                rings.extend(part)
        elif geom["type"] == "Polygon":
            rings.extend(geom["coordinates"])
        else:
            raise RuntimeError(f"unexpected geometry type {geom['type']} for {name}")
        for ring in rings:
            coords = [list(pt) for pt in ring]
            if coords and coords[0] != coords[-1]:
                coords.append(coords[0])
            features.append({
                "type": "Feature",
                "properties": {
                    "title": f"{name} County",
                    "name": name,
                    "geoid": geoid,
                    "type": "County",
                },
                "geometry": {"type": "LineString", "coordinates": coords},
            })

    fc = {"type": "FeatureCollection", "name": "SMRA County Lines",
          "crs": {"type": "name", "properties": {"name": "EPSG:4326"}},
          "features": features}
    with open(out_path, "w") as f:
        json.dump(fc, f, indent=2)

    with open(out_path) as f:
        parsed = json.load(f)

    print(f"[County Lines] {os.path.basename(out_path)}")
    print(f"  features: {len(parsed['features'])} (type={parsed['type']})")
    ok = True
    for feat in parsed["features"]:
        g = feat["geometry"]
        p = feat["properties"]
        coords = g["coordinates"]
        lons = [c[0] for c in coords]
        lats = [c[1] for c in coords]
        checks = [
            g["type"] == "LineString",
            len(coords) >= 4,
            coords[0] == coords[-1],
            p["title"] == f"{p['name']} County",
            p["geoid"] in expected,
            -180 <= min(lons) and max(lons) <= 180,
            -90 <= min(lats) and max(lats) <= 90,
            # PA bounds — catches a lon/lat swap (the real trap here)
            38.5 < min(lats) and max(lats) < 41.5,
            -79.5 < min(lons) and max(lons) < -75.0,
        ]
        status = "PASS" if all(checks) else "FAIL"
        if not all(checks):
            ok = False
        print(f"  {status}  {p['title']:<22} pts={len(coords):<6} bbox=({min(lats):.4f}..{max(lats):.4f}N, {min(lons):.4f}..{max(lons):.4f}W)")
    ok = ok and (seen == expected)
    print(f"  feature set == 8 counties: {'PASS' if seen == expected else 'FAIL'} ({len(seen)} seen)")
    print(f"  => {'PASS' if ok else 'FAIL'}")
    return {"path": out_path, "sha256": sha256_file(out_path), "all_ok": ok}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    results = []
    for label, stem, src_name, palette in SOURCES:
        results.append(export_tif(label, stem, src_name, palette))
    gj = export_geojson()
    cl = export_county_lines()

    # summary
    print()
    print("=== SUMMARY ===")
    for r in results:
        print(f"{os.path.basename(r['path']):<42} {'PASS' if r['all_ok'] else 'FAIL'}  {r['size_mb']:.2f} MB  {r['nodata_pct']:.2f}% nodata")
    print(f"{os.path.basename(gj['path']):<42} {'PASS' if gj['all_ok'] else 'FAIL'}")
    print(f"{os.path.basename(cl['path']):<42} {'PASS' if cl['all_ok'] else 'FAIL'}")
    all_ok = all(r["all_ok"] for r in results) and gj["all_ok"] and cl["all_ok"]

    files = sorted(os.listdir(OUT_DIR))
    print(f"\nCalTopo_exports/ contains {len(files)} files (expected 9): {files}")
    files_ok = len(files) == 9

    print()
    print("PY-CALTOPO-DONE")
    print("sha256 of each file:")
    for f in files:
        print(f"  {sha256_file(os.path.join(OUT_DIR, f))}  {f}")

    if not (all_ok and files_ok):
        print("RESULT: FAIL")
        sys.exit(1)
    print("RESULT: PASS")


if __name__ == "__main__":
    main()
