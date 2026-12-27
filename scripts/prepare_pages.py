#!/usr/bin/env python3
"""Assemble the static Pages folder: site files, bank data, and visual aids."""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"


def copytree(src: Path, dest: Path) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest)


def main() -> int:
    data_dest = SITE / "data"
    data_dest.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "data" / "bank.json", data_dest / "bank.json")
    this_week = ROOT / "data" / "this-week.json"
    if this_week.exists():
        shutil.copy2(this_week, data_dest / "this-week.json")
    copytree(ROOT / "assets", SITE / "assets")
    print("prepared site for Pages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
