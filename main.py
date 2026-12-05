#!/usr/bin/env python3
"""Copy entry.png to the output directory (standard library only).

Usage:
    python3 main.py            # copies to /output/entry.png
    MAKEFUN_OUTPUT_DIR=out python3 main.py   # copies to out/entry.png

Self-checks before finishing:
  * entry.png exists next to this file and starts with the PNG magic bytes
  * size is at most 1 MiB (1048576 bytes)
  * dimensions are at most 1024x1024 (read from the IHDR chunk)
  * the file ends with a whole IEND chunk (the image is complete, not cut off)
  * the copy is byte-identical to the source
"""

import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
MAX_BYTES = 1048576
MAX_DIM = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_dimensions(data):
    """Return (width, height) from the IHDR chunk; standard library only."""
    if len(data) < 33 or data[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file")
    # IHDR chunk: 8-byte signature, 4-byte length, 4-byte type "IHDR",
    # then width (4 bytes BE) and height (4 bytes BE).
    length, ctype = struct.unpack(">I4s", data[8:16])
    if ctype != b"IHDR" or length != 13:
        raise ValueError("missing IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    if not os.path.isfile(SRC):
        print(f"error: {SRC} not found", file=sys.stderr)
        return 1

    with open(SRC, "rb") as fh:
        data = fh.read()

    if data[:8] != PNG_MAGIC:
        print("error: entry.png is not a PNG file", file=sys.stderr)
        return 1

    size = len(data)
    if size > MAX_BYTES:
        print(f"error: entry.png is {size} bytes, over the "
              f"{MAX_BYTES} byte limit", file=sys.stderr)
        return 1

    width, height = png_dimensions(data)
    if width > MAX_DIM or height > MAX_DIM:
        print(f"error: entry.png is {width}x{height}, over the "
              f"{MAX_DIM}x{MAX_DIM} limit", file=sys.stderr)
        return 1

    # The PNG must end with a whole IEND chunk: 4-byte length (0),
    # 4-byte type "IEND", 4-byte CRC. A file cut off mid-chunk fails the
    # kit's "whole image" gate even when the header looks fine.
    if len(data) < 12 or data[-12:-8] != b"\x00\x00\x00\x00" \
            or data[-8:-4] != b"IEND":
        print("error: entry.png has no whole IEND chunk at its end",
              file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(dst, "wb") as fh:
        fh.write(data)

    if sha256_file(dst) != sha256_file(SRC):
        print("error: copy is not byte-identical to entry.png",
              file=sys.stderr)
        return 1
    if os.path.getsize(dst) != size:
        print(f"error: copy size differs from entry.png",
              file=sys.stderr)
        return 1

    print(f"ok: entry.png {width}x{height} {size} bytes "
          f"sha256={hashlib.sha256(data).hexdigest()}")
    print(f"ok: copied byte-identical to {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
