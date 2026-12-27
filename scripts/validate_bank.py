#!/usr/bin/env python3
"""Validate the example bank against schema rules and content checks. Stdlib only."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BANK_PATH = ROOT / "data" / "bank.json"
SCHEMA_PATH = ROOT / "data" / "schema.json"

TECHNIQUES = {
    "fearmongering",
    "scapegoating",
    "false_dichotomy",
    "decontextualization",
    "astroturfing",
    "ad_hominem",
    "clean",
}
FORMATS = {"headline", "post"}
DIFFICULTIES = {"easy", "medium", "hard"}
SPLITS = {"live", "held_out"}

# Real-world political / identity terms that must not appear in this apolitical bank.
BLOCKLIST = [
    "democrat",
    "republican",
    "labour party",
    "tory",
    "biden",
    "trump",
    "putin",
    "election",
    "parliament",
    "congress",
    "vaccine mandate",
    "immigrant",
    "muslim",
    "christian",
    "jewish",
    "hindu",
]


def load_json(path: Path):
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def validate_item(item: dict, seen_ids: set[str], seen_text: set[str]) -> list[str]:
    errors: list[str] = []
    required = [
        "id",
        "text",
        "format",
        "techniques",
        "cues",
        "explanation",
        "difficulty",
        "fictional",
        "split",
    ]
    for key in required:
        if key not in item:
            errors.append(f"{item.get('id', '?')}: missing {key}")
    if errors:
        return errors

    iid = item["id"]
    if not isinstance(iid, str) or not iid.startswith("md-"):
        errors.append(f"{iid}: id must look like md-001")
    if iid in seen_ids:
        errors.append(f"{iid}: duplicate id")
    seen_ids.add(iid)

    text = item["text"]
    if not isinstance(text, str) or len(text) < 12:
        errors.append(f"{iid}: text too short")
    if text in seen_text:
        errors.append(f"{iid}: duplicate text")
    seen_text.add(text)

    if item["format"] not in FORMATS:
        errors.append(f"{iid}: bad format")
    if item["difficulty"] not in DIFFICULTIES:
        errors.append(f"{iid}: bad difficulty")
    if item["split"] not in SPLITS:
        errors.append(f"{iid}: bad split")
    if item["fictional"] is not True:
        errors.append(f"{iid}: fictional must be true")

    techs = item["techniques"]
    if not isinstance(techs, list) or not techs:
        errors.append(f"{iid}: techniques must be a non-empty list")
        techs = []
    if len(techs) != len(set(techs)):
        errors.append(f"{iid}: duplicate techniques")
    for tech in techs:
        if tech not in TECHNIQUES:
            errors.append(f"{iid}: unknown technique {tech}")
    if "clean" in techs and len(techs) != 1:
        errors.append(f"{iid}: clean cannot mix with other techniques")

    cues = item["cues"]
    if not isinstance(cues, list):
        errors.append(f"{iid}: cues must be a list")
        cues = []
    if techs == ["clean"]:
        if cues:
            errors.append(f"{iid}: clean items should not list manipulation cues")
    else:
        if not cues:
            errors.append(f"{iid}: manipulation items need at least one cue")
        for cue in cues:
            if cue not in text:
                errors.append(f"{iid}: cue not found in text: {cue!r}")

    expl = item["explanation"]
    if not isinstance(expl, str) or len(expl) < 20:
        errors.append(f"{iid}: explanation too short")

    lowered = text.lower()
    for term in BLOCKLIST:
        if " " in term:
            hit = term in lowered
        else:
            hit = re.search(rf"\b{re.escape(term)}\b", lowered) is not None
        if hit:
            errors.append(f"{iid}: blocked real-world term {term!r}")

    extra = set(item) - set(required)
    if extra:
        errors.append(f"{iid}: unexpected fields {sorted(extra)}")
    return errors


def validate_bank(bank: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(bank, dict):
        return ["bank must be an object"]
    for key in ("version", "license", "items"):
        if key not in bank:
            errors.append(f"bank missing {key}")
    items = bank.get("items")
    if not isinstance(items, list):
        return errors + ["items must be a list"]
    if len(items) < 150:
        errors.append(f"need at least 150 items, found {len(items)}")

    seen_ids: set[str] = set()
    seen_text: set[str] = set()
    for item in items:
        if not isinstance(item, dict):
            errors.append("item is not an object")
            continue
        errors.extend(validate_item(item, seen_ids, seen_text))

    counts = Counter()
    clean = 0
    held = 0
    live = 0
    for item in items:
        techs = item.get("techniques") or []
        if techs == ["clean"]:
            clean += 1
        for tech in techs:
            counts[tech] += 1
        if item.get("split") == "held_out":
            held += 1
        elif item.get("split") == "live":
            live += 1

    for tech in TECHNIQUES - {"clean"}:
        if counts[tech] < 15:
            errors.append(f"technique {tech} has only {counts[tech]} items")
    if items:
        ratio = clean / len(items)
        if ratio < 0.20 or ratio > 0.35:
            errors.append(f"clean share {ratio:.2%} is outside 20-35%")
    if held < 21:
        errors.append(f"held-out pool too small: {held}")
    if live < 80:
        errors.append(f"live pool too small: {live}")
    return errors


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    path = Path(argv[0]) if argv else BANK_PATH
    if not SCHEMA_PATH.exists():
        print(f"missing schema: {SCHEMA_PATH}", file=sys.stderr)
        return 1
    bank = load_json(path)
    errors = validate_bank(bank)
    if errors:
        print(f"{len(errors)} validation error(s):")
        for err in errors:
            print(f"  - {err}")
        return 1
    items = bank["items"]
    counts = Counter(t for it in items for t in it["techniques"])
    print(f"OK {len(items)} items")
    for tech in sorted(counts):
        print(f"  {tech}: {counts[tech]}")
    print(f"  live: {sum(1 for it in items if it['split']=='live')}")
    print(f"  held_out: {sum(1 for it in items if it['split']=='held_out')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
