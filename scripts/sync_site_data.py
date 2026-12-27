#!/usr/bin/env python3
"""Copy bank files into the static site. Stdlib only."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE_DATA = ROOT / "site" / "data"


def main() -> int:
    SITE_DATA.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "data" / "bank.json", SITE_DATA / "bank.json")
    this_week = ROOT / "data" / "this-week.json"
    if this_week.exists():
        shutil.copy2(this_week, SITE_DATA / "this-week.json")
    else:
        bank = json.loads((ROOT / "data" / "bank.json").read_text(encoding="utf-8"))
        live = [it for it in bank["items"] if it["split"] == "live"][:7]
        payload = {
            "week": "starter",
            "item_ids": [it["id"] for it in live],
            "items": live,
            "held_out_remaining": sum(1 for it in bank["items"] if it["split"] == "held_out"),
        }
        (SITE_DATA / "this-week.json").write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        this_week.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"synced site data to {SITE_DATA}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
