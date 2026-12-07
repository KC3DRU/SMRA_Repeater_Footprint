#!/usr/bin/env python3
"""Build class-index rasters from the RGB coverage rasters.

Reads each <stem>.tif + sibling <stem>.dcf palette, decodes each pixel's signal
level by nearest-palette-color (packed-color LUT), and writes
SMRA_Repeaters/<stem>_intensity.tif:

  single-band uint8:
    values 0..3 = class index (0 = weakest, 3 = strongest),
    255 = no coverage (white background, plus anything decoded at or below
    the -110 dBm cut).

Class mapping (decoded palette level -> class), 4 classes x three 10 dB bands:
    -110..-90 dBm -> 0   (Layer 0, "(-110) - (-90)")
    -80..-60  dBm -> 1   (Layer 1, "(-80) - (-60)")
    -50..-30  dBm -> 2   (Layer 2, "(-50) - (-30)")
    -20..0    dBm -> 3   (Layer 3, "(-20) - (0)")
Levels below -110 are cleared (no ham-radio signal).

Run from repo root:  python3 QGIS_scripts/build_intensity_rasters.py
"""
import hashlib
import re
from pathlib import Path

import numpy as np
from PIL import Image
from osgeo import gdal

REPO = Path(__file__).resolve().parent.parent
OUT_DIR = REPO / "SMRA_Repeaters"

CUT_DBM = -110
N_CLASSES = 4  # 4 classes, one per 3-band (30 dB) grouping
NODATA = 255

STEMS = [
    "LambsGap_440",
    "3SquaresHollow_146",
    "3SquaresHollow_440",
    "SouthMtn_143",
    "SouthMtn_440",
    "EOC",
    "EOC_440",
]

DCF_RE = re.compile(r"([+-]?\d+):\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)")


def read_palette(dcf_path):
    entries = []
    for line in dcf_path.read_text().splitlines():
        m = DCF_RE.search(line)
        if m:
            entries.append((int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))))
    if not entries:
        raise SystemExit(f"No palette entries parsed from {dcf_path}")
    cols = np.array([[r, g, b] for _, r, g, b in entries], dtype=np.float32)
    dbms = np.array([lvl for lvl, _, _, _ in entries], dtype=np.float32)
    return cols, dbms


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def build_one(stem):
    src_tif = OUT_DIR / f"{stem}.tif"
    dst_tif = OUT_DIR / f"{stem}_intensity.tif"
    dcf_path = OUT_DIR / f"{stem}.dcf"

    if dst_tif.exists() and dst_tif.stat().st_mtime >= src_tif.stat().st_mtime:
        print(f"{stem}: up to date ({dst_tif})")
        return dst_tif

    if not src_tif.exists():
        raise SystemExit(f"Missing source raster: {src_tif}")
    if not dcf_path.exists():
        raise SystemExit(f"Missing palette: {dcf_path}")

    cols, dbms = read_palette(dcf_path)

    ds = gdal.Open(str(src_tif), gdal.GA_ReadOnly)
    if ds is None:
        raise SystemExit(f"GDAL cannot open {src_tif}")
    W, H = ds.RasterXSize, ds.RasterYSize
    geotransform = ds.GetGeoTransform()
    projection = ds.GetProjection()

    arr = np.array(Image.open(src_tif).convert("RGB"))  # (H, W, 3) uint8
    assert arr.shape[0] == H and arr.shape[1] == W, (arr.shape, (H, W))

    # packed 32-bit pixel ids for fast lookup
    packed = (
        arr[:, :, 0].astype(np.uint32) * 65536
        + arr[:, :, 1].astype(np.uint32) * 256
        + arr[:, :, 2].astype(np.uint32)
    )
    uniq, inv = np.unique(packed, return_inverse=True)

    lut = np.full(uniq.shape[0], NODATA, dtype=np.float32)
    for i, v in enumerate(uniq):
        r, g, b = (v >> 16) & 0xff, (v >> 8) & 0xff, v & 0xff
        if (r, g, b) == (255, 255, 255):
            continue  # background -> nodata
        rgb = np.array([r, g, b], dtype=np.float32)
        d2 = ((cols - rgb) ** 2).sum(axis=1)
        nearest = int(np.argmin(d2))
        if dbms[nearest] < CUT_DBM:
            continue  # decoded level below the cut -> no coverage
        lut[i] = float((dbms[nearest] + 110) // 30)

    class_idx = lut[inv].reshape(H, W).astype(np.uint8)

    dst = gdal.GetDriverByName("GTiff").Create(
        str(dst_tif), W, H, 1, gdal.GDT_Byte,
        ["TILED=YES", "BLOCKXSIZE=256", "BLOCKYSIZE=256"],
    )
    dst.SetGeoTransform(geotransform)
    dst.SetProjection(projection)
    band = dst.GetRasterBand(1)
    band.SetNoDataValue(NODATA)
    band.WriteArray(class_idx)
    band.FlushCache()
    dst = None

    sha = sha256_file(dst_tif)
    print(f"{stem}: wrote {dst_tif} ({H}x{W}, sha256={sha[:16]}...)")
    return dst_tif


def main():
    for stem in STEMS:
        build_one(stem)


if __name__ == "__main__":
    main()
