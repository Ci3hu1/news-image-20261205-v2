#!/usr/bin/env python3
"""Entrypoint: copy the pre-rendered poster to the output directory.

Stdlib only: the grader runs Python 3.13 with no third-party packages, so
this file imports nothing beyond os/shutil/sys/pathlib. The poster is
rendered at build time by render_poster.py (Pillow) and shipped as entry.png.
Edition: 5 December 2026
"""
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC, out_dir / "entry.png")


if __name__ == "__main__":
    main()
    sys.exit()
