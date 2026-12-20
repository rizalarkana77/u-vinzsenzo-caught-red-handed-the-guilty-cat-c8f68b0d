#!/usr/bin/env python3
"""Caught Red-Handed: The Guilty Cat.

Writes one wordless picture to the output directory: a dramatically
guilty orange tabby beside a freshly knocked-over coffee mug, one
coffee-stained paw raised, a paw-print trail in the spill leading
straight to the suspect, and enormous innocent eyes looking anywhere
except at the evidence.

The program verifies the bundled PNG before streaming it out, so a
corrupt asset fails loudly instead of shipping a broken entry.
"""

import os
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024


def output_dir() -> str:
    """Where the harness expects entry.png."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def read_header(path: str) -> tuple[int, int]:
    """Return (width, height) from the PNG IHDR chunk."""
    with open(path, "rb") as handle:
        signature = handle.read(8)
        if signature != PNG_SIGNATURE:
            raise ValueError("entry asset is not a PNG")
        length = struct.unpack(">I", handle.read(4))[0]
        kind = handle.read(4)
        if kind != b"IHDR" or length != 13:
            raise ValueError("first PNG chunk is not IHDR")
        width, height = struct.unpack(">II", handle.read(8))
    return width, height


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    size = os.path.getsize(source)
    if size > MAX_BYTES:
        raise ValueError(f"entry.png is {size} bytes, over the 1 MiB cap")
    width, height = read_header(source)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(f"entry.png is {width}x{height}, expected 1024x1024")
    target_dir = output_dir()
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, "entry.png")
    with open(source, "rb") as src, open(target, "wb") as dst:
        while True:
            chunk = src.read(65536)
            if not chunk:
                break
            dst.write(chunk)
    print(f"wrote {target} ({size} bytes, {width}x{height})")
    # Deterministic by construction: the same bundled bytes every run,
    # no clock, no randomness, no network.
    return 0


if __name__ == "__main__":
    sys.exit(main())
