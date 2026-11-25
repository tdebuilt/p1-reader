#!/usr/bin/env python3
"""Publish a locally built P1 Reader firmware for updates pulled from a manifest URL.

Copies the OTA image next to the manifest, then writes the manifest last (atomic rename), so a
device never reads a manifest that points to a missing or partial file. Keeps the last 3 images.

    python3 tools/publish.py --firmware firmware.ota.bin --name compteur-p1 \
        --version 2026.11.25.1430 --chip ESP32-H2 --out /srv/www/p1-reader

The device compares the manifest version with its own (esphome.project.version) and offers the
update when they differ: always publish the version the firmware was compiled with.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

KEEP = 3
CHIPS = ("ESP32", "ESP32-C3", "ESP32-C5", "ESP32-C6", "ESP32-H2", "ESP32-S2", "ESP32-S3")


def digest(path: Path, algo: str) -> str:
    h = hashlib.new(algo)
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def atomic_write(path: Path, data: bytes) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--firmware", required=True, type=Path, help="OTA image (firmware.ota.bin)")
    p.add_argument("--name", required=True, help="device name, used for the file names")
    p.add_argument("--version", required=True, help="version the firmware was compiled with")
    p.add_argument("--chip", required=True, choices=CHIPS, help="chip family of the device")
    p.add_argument("--out", required=True, type=Path, help="directory served over HTTP")
    p.add_argument("--summary", default="", help="text shown in the Home Assistant update entity")
    a = p.parse_args()

    if not re.fullmatch(r"[a-z0-9-]+", a.name):
        sys.exit(f"invalid name: {a.name}")
    if not re.fullmatch(r"[0-9A-Za-z.+-]+", a.version):
        sys.exit(f"invalid version: {a.version}")
    if not a.firmware.is_file() or a.firmware.stat().st_size == 0:
        sys.exit(f"firmware not found or empty: {a.firmware}")
    a.out.mkdir(parents=True, exist_ok=True)

    image = f"{a.name}-{a.version}.ota.bin"
    target = a.out / image
    tmp = a.out / f".{image}.tmp"
    shutil.copyfile(a.firmware, tmp)
    os.chmod(tmp, 0o644)
    os.replace(tmp, target)

    md5 = digest(target, "md5")
    if md5 != digest(a.firmware, "md5"):
        target.unlink()
        sys.exit("copy check failed")

    manifest = {
        "name": a.name,
        "version": a.version,
        "builds": [
            {
                "chipFamily": a.chip,
                "ota": {
                    "path": image,
                    "md5": md5,
                    "sha256": digest(target, "sha256"),
                    "summary": a.summary or f"{a.name} {a.version}",
                },
            }
        ],
    }
    atomic_write(a.out / f"{a.name}.manifest.json", (json.dumps(manifest, indent=2) + "\n").encode())

    images = sorted(a.out.glob(f"{a.name}-*.ota.bin"), key=lambda f: f.stat().st_mtime, reverse=True)
    for old in images[KEEP:]:
        old.unlink()

    print(f"published {a.name} {a.version} ({target.stat().st_size} bytes, md5 {md5})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
