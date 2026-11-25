#!/usr/bin/env bash
# Build a P1 Reader device and publish it for updates pulled from a manifest URL
# (packages/update-from-url.yaml). For an ESPHome running outside Home Assistant.
#
#   tools/build.sh <device.yaml> <directory served over HTTP>
#
# The version is the build time (2026.11.25.1430): the device offers the update as soon as the
# published version differs from its own. Set ESPHOME to use another esphome binary.
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "usage: $0 <device.yaml> <served directory>" >&2
  exit 2
fi
config=$1
out=$2
esphome=${ESPHOME:-esphome}
here=$(cd "$(dirname "$0")" && pwd)
version=$(date +%Y.%-m.%-d.%H%M)

resolved=$("$esphome" -s firmware_version "$version" config "$config" 2>/dev/null)
name=$(awk '/^esphome:/{f=1;next} /^[^ ]/{f=0} f&&/^  name:/{print $2; exit}' <<<"$resolved")
variant=$(awk '/^esp32:/{f=1;next} /^[^ ]/{f=0} f&&/^  variant:/{print $2; exit}' <<<"$resolved")
if [[ -z $name || -z $variant ]]; then
  echo "cannot read the device name or the ESP32 variant from $config" >&2
  exit 1
fi
if ! grep -q "platform: http_request" <<<"$resolved"; then
  echo "$config does not include packages/update-from-url.yaml: the device would never fetch it" >&2
  exit 1
fi
# ESP32H2 -> ESP32-H2, the chip family the device looks for in the manifest
chip=$variant
[[ $chip != ESP32 ]] && chip="ESP32-${chip#ESP32}"

"$esphome" -s firmware_version "$version" compile "$config"

firmware="$(dirname "$config")/.esphome/build/$name/build/firmware.ota.bin"
python3 "$here/publish.py" --firmware "$firmware" --name "$name" --version "$version" \
  --chip "$chip" --out "$out"
