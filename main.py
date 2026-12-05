#!/usr/bin/env python3
"""Deterministic publisher for the news-image-20261205 v2 entry.

Reads entry.png next to this file, validates that it is a 1024x1024
PNG within the 1 MiB size limit, and copies it byte-for-byte to the
output directory. No network access, no other files read.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

PNG_MAGIC = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])
MAX_BYTES = 1_048_576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def fail(message):
    print("error: " + message, file=sys.stderr)
    sys.exit(1)


def read_ihdr_dimensions(data):
    """Parse the IHDR chunk and return (width, height)."""
    if len(data) < 33:
        fail("file too small to contain a PNG IHDR chunk")
    chunk_length = struct.unpack(">I", data[8:12])[0]
    chunk_type = data[12:16]
    if chunk_type != b"IHDR":
        fail("first PNG chunk is not IHDR")
    if chunk_length != 13:
        fail("IHDR chunk has unexpected length %d" % chunk_length)
    width = struct.unpack(">I", data[16:20])[0]
    height = struct.unpack(">I", data[20:24])[0]
    return width, height


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        fail("entry.png not found next to main.py (%s)" % source)

    data = source.read_bytes()

    if len(data) > MAX_BYTES:
        fail(
            "entry.png is %d bytes, over the 1,048,576 byte limit"
            % len(data)
        )

    if data[:8] != PNG_MAGIC:
        fail("entry.png does not start with the PNG magic bytes")

    width, height = read_ihdr_dimensions(data)
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        fail(
            "entry.png is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    destination = out_dir / "entry.png"
    shutil.copyfile(source, destination)

    copied = destination.stat().st_size
    if copied != len(data):
        fail("copied file size %d differs from source %d" % (copied, len(data)))

    print("wrote %s (%d bytes)" % (destination, copied))
    return 0


if __name__ == "__main__":
    sys.exit(main())
