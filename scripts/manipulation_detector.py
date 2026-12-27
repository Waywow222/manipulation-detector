#!/usr/bin/env python3
"""Manipulation Detector CLI: validate, stats, and a terminal drill. Stdlib only."""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BANK_PATH = ROOT / "data" / "bank.json"

LABELS = [
    ("1", "fearmongering"),
    ("2", "scapegoating"),
    ("3", "false_dichotomy"),
    ("4", "decontextualization"),
    ("5", "astroturfing"),
    ("6", "ad_hominem"),
    ("7", "clean"),
]
LABEL_BY_KEY = {k: v for k, v in LABELS}
PRETTY = {
    "fearmongering": "Fearmongering",
    "scapegoating": "Scapegoating",
    "false_dichotomy": "False dichotomy",
    "decontextualization": "Decontextualization",
    "astroturfing": "Astroturfing / coordinated amplification",
    "ad_hominem": "Ad hominem",
    "clean": "Clean / no technique",
}


def load_bank(path: Path = BANK_PATH) -> dict:
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def cmd_validate(_: argparse.Namespace) -> int:
    sys.path.insert(0, str(ROOT / "scripts"))
    from validate_bank import main as validate_main

    return validate_main([])


def cmd_stats(args: argparse.Namespace) -> int:
    bank = load_bank(args.bank)
    items = bank["items"]
    counts = Counter(t for it in items for t in it["techniques"])
    print(f"Manipulation Detector bank v{bank.get('version')}")
    print(f"items: {len(items)}")
    print(f"live: {sum(1 for it in items if it['split']=='live')}")
    print(f"held_out: {sum(1 for it in items if it['split']=='held_out')}")
    print("techniques:")
    for tech, n in sorted(counts.items()):
        print(f"  {PRETTY.get(tech, tech)}: {n}")
    diffs = Counter(it["difficulty"] for it in items)
    print("difficulty:")
    for diff, n in sorted(diffs.items()):
        print(f"  {diff}: {n}")
    formats = Counter(it["format"] for it in items)
    print("format:")
    for fmt, n in sorted(formats.items()):
        print(f"  {fmt}: {n}")
    return 0


def prompt_choice() -> str | None:
    print("Pick a technique:")
    for key, tech in LABELS:
        print(f"  {key}. {PRETTY[tech]}")
    print("  q. quit")
    raw = input("> ").strip().lower()
    if raw in {"q", "quit"}:
        return None
    return LABEL_BY_KEY.get(raw)


def cmd_drill(args: argparse.Namespace) -> int:
    bank = load_bank(args.bank)
    pool = [it for it in bank["items"] if it["split"] == "live"]
    if args.held_out:
        pool = [it for it in bank["items"] if it["split"] == "held_out"]
    if not pool:
        print("no items in the selected pool", file=sys.stderr)
        return 1
    rng = random.Random(args.seed)
    n = min(args.count, len(pool))
    sample = rng.sample(pool, n)
    score = 0
    print("Manipulation Detector terminal drill")
    print("All items are fictional. Technique, not politics.\n")
    for i, item in enumerate(sample, start=1):
        print(f"Item {i}/{n} · {item['format']} · {item['difficulty']}")
        print(item["text"])
        choice = prompt_choice()
        if choice is None:
            print("stopped")
            break
        expected = item["techniques"]
        ok = choice in expected
        if ok:
            score += 1
            print("Correct.")
        else:
            pretty = ", ".join(PRETTY[t] for t in expected)
            print(f"Not quite. Labeled: {pretty}.")
        if item["cues"]:
            print("Cue words:", "; ".join(item["cues"]))
        print(item["explanation"])
        print()
    print(f"Score: {score}/{n}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manipulation Detector CLI")
    parser.add_argument("--bank", type=Path, default=BANK_PATH)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_val = sub.add_parser("validate", help="validate the example bank")
    p_val.set_defaults(func=cmd_validate)

    p_stats = sub.add_parser("stats", help="print bank statistics")
    p_stats.set_defaults(func=cmd_stats)

    p_drill = sub.add_parser("drill", help="run a terminal practice drill")
    p_drill.add_argument("--count", type=int, default=5)
    p_drill.add_argument("--seed", type=int, default=None)
    p_drill.add_argument("--held-out", action="store_true", help="draw from the held-out pool")
    p_drill.set_defaults(func=cmd_drill)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
