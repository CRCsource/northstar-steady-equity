"""Northstar Steady Equity — sandbox entrypoint for predicted-stocks-week-01.

Team strategy: a conservative SPY/QQQ allocation (broad-market core with a
modest growth tilt), sized to favour steady compounding over concentrated
single-name bets. The live bot that maintains this allocation runs in bot.py
on our own infrastructure; this sandbox entrypoint only publishes the
resulting PREDICTED.json by copying it from MAKEFUN_BOT_DIR to
MAKEFUN_OUTPUT_DIR (program/v1, Python 3.13, stdlib only, no network).
"""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import sys


def main() -> int:
    bot_dir = Path(os.environ.get("MAKEFUN_BOT_DIR", "/bot"))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    src = bot_dir / "PREDICTED.json"
    dst = output_dir / "PREDICTED.json"
    try:
        shutil.copyfile(src, dst)
        src_size = src.stat().st_size
        dst_size = dst.stat().st_size
    except OSError as exc:
        print(f"PREDICTED.json could not be copied from {bot_dir}: {exc}", file=sys.stderr)
        return 1
    if dst_size != src_size:
        print(
            f"PREDICTED.json size mismatch after copy: source {src_size} bytes, "
            f"destination {dst_size} bytes",
            file=sys.stderr,
        )
        return 1
    print(f"Copied PREDICTED.json ({dst_size} bytes) to {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
