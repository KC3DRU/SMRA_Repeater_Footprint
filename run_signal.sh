#!/usr/bin/env bash
# run_signal.sh — Run signalserver and convert the PPM output to GeoTIFF
# Usage: ./run_signal.sh [-sdf ./demFiles] [-lat 40.213049] [-lon -77.159131] \
#                        [-f 146] [-erp 50] [-txh 60] [-rxh 15] \
#                        [-R 45] [-dbm] [-dbg] -o ./coverageMaps/smraEOC [-res 3600]
#
# The -o flag is required. All other flags are passed through to signalserver.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SIGNALSERVER="${SCRIPT_DIR}/src/build/signalserver"
GDAL="gdal_translate"

# Defaults
DEM_DIR="./demFiles"
LAT=40.213049
LON=-77.159131
FREQ=146
ERP=50
TXH=60
RXH=15
RAIN=45
MODE="dbm"  # default model type
DBG=0       # debug flag
RES=3600    # resolution in meters
OUT=""

# Parse arguments
while [[ $# -gt 0 ]]; do
    case "$1" in
        -sdf)  DEM_DIR="$2"; shift 2 ;;
        -lat)  LAT="$2"; shift 2 ;;
        -lon)  LON="$2"; shift 2 ;;
        -f)    FREQ="$2"; shift 2 ;;
        -erp)  ERP="$2"; shift 2 ;;
        -txh)  TXH="$2"; shift 2 ;;
        -rxh)  RXH="$2"; shift 2 ;;
        -R)    RAIN="$2"; shift 2 ;;
        -dbm)  MODE="dbm"; shift ;;
        -dbw)  MODE="dbw"; shift ;;
        -dbg)  DBG=1; shift ;;
        -o)    OUT="$2"; shift 2 ;;
        -res)  RES="$2"; shift 2 ;;
        -h|--help)
            echo "Usage: $0 [options]"
            echo "  -sdf DIR    DEM directory (default: ./demFiles)"
            echo "  -lat LAT    Latitude (default: 40.213049)"
            echo "  -lon LON    Longitude (default: -77.159131)"
            echo "  -f FREQ     Frequency in MHz (default: 146)"
            echo "  -erp ERP    ERP in dBW (default: 50)"
            echo "  -txh H      Tower height (default: 60)"
            echo "  -rxh H      Rx height (default: 15)"
            echo "  -R RAIN     Rain percentage (default: 45)"
            echo "  -dbm        Signal strength mode (default)"
            echo "  -dbw        Power mode"
            echo "  -dbg        Enable debug output"
            echo "  -o FILE     Output file base name (required)"
            echo "  -res M      Resolution in meters (default: 3600)"
            exit 0
            ;;
        *) echo "Unknown option: $1"; exit 1 ;;
    esac
done

if [[ -z "$OUT" ]]; then
    echo "Error: -o flag is required"
    exit 1
fi

# Determine input and output file names
IN_FILE="${OUT}.ppm"
OUT_TIF="${OUT}.tif"

echo "=== Signal Coverage Model ==="
echo "Running signalserver..."

# Run signalserver, capture all output (spdlog writes to stdout by default)
STDERR_FILE=$(mktemp)
"$SIGNALSERVER" \
    -sdf "$DEM_DIR" \
    -lat "$LAT" -lon "$LON" \
    -f "$FREQ" -erp "$ERP" -txh "$TXH" -rxh "$RXH" \
    -R "$RAIN" -"$MODE" \
    $([ "$DBG" -eq 1 ] && echo "-dbg") \
    -o "$OUT" -res "$RES" \
    &>"$STDERR_FILE"

echo ""
echo "=== Processing Output ==="

# Extract area boundaries from the last line of captured output
BOUNDARIES=$(grep "Area boundaries" "$STDERR_FILE" | tail -1)

if [[ -z "$BOUNDARIES" ]]; then
    echo "ERROR: Could not find 'Area boundaries' in signalserver output."
    echo "Captured output was:"
    cat "$STDERR_FILE"
    rm -f "$STDERR_FILE"
    exit 1
fi

# Parse the four values: north | east | south | west
# spdlog prefix: [timestamp] [level] Area boundaries:N | E | S | W
BOUNDARIES=$(echo "$BOUNDARIES" | sed 's/^.*Area boundaries://')
NORTH=$(echo "$BOUNDARIES" | tr '|' '\n' | sed -n '1p' | tr -d ' ')
EAST=$(echo "$BOUNDARIES" | tr '|' '\n' | sed -n '2p' | tr -d ' ')
SOUTH=$(echo "$BOUNDARIES" | tr '|' '\n' | sed -n '3p' | tr -d ' ')
WEST=$(echo "$BOUNDARIES" | tr '|' '\n' | sed -n '4p' | tr -d ' ')

# gdal needs: -a_ullr west north east south (upper-left lon, upper-left lat, lower-right lon, lower-right lat)
echo "  North: $NORTH"
echo "  South: $SOUTH"
echo "  East:  $EAST"
echo "  West:  $WEST"

if [[ ! -f "$IN_FILE" ]]; then
    echo "ERROR: Expected output file '$IN_FILE' not found."
    rm -f "$STDERR_FILE"
    exit 1
fi

rm -f "$STDERR_FILE"

echo ""
echo "Converting to GeoTIFF..."
$GDAL -of GTiff \
    -a_srs EPSG:4326 \
    -a_ullr "$WEST" "$NORTH" "$EAST" "$SOUTH" \
    -a_nodata 255 \
    "$IN_FILE" "$OUT_TIF"

echo ""
echo "=== Complete ==="
echo "  Input PPM:   $IN_FILE"
echo "  Output TIFF: $OUT_TIF"
