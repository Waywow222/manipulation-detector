#!/usr/bin/env python3
"""Move a deterministic weekly batch from held-out into the live this-week set.

No network, no secrets. Dry-run prints the plan and writes nothing.
When the held-out pool cannot fill a batch, exit 2 so the workflow can open an issue.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BANK_PATH = ROOT / "data" / "bank.json"
THIS_WEEK_PATH = ROOT / "data" / "this-week.json"
CHANGELOG_PATH = ROOT / "CHANGELOG.md"
SITE_THIS_WEEK = ROOT / "site" / "this-week.html"
BATCH_SIZE = 7
LOW_POOL = 14


def load_json(path: Path):
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def dump_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def iso_week(d: date) -> str:
    year, week, _ = d.isocalendar()
    return f"{year}-W{week:02d}"


def pick_batch(held: list[dict], size: int) -> list[dict]:
    """Round-robin across primary labels so a week is mixed, then by id."""
    buckets: dict[str, list[dict]] = {}
    for item in sorted(held, key=lambda it: it["id"]):
        label = item["techniques"][0] if len(item["techniques"]) == 1 else "mixed"
        buckets.setdefault(label, []).append(item)
    order = [
        "fearmongering",
        "clean",
        "scapegoating",
        "false_dichotomy",
        "decontextualization",
        "astroturfing",
        "ad_hominem",
        "mixed",
    ]
    picked: list[dict] = []
    while len(picked) < size:
        progressed = False
        for label in order:
            bucket = buckets.get(label) or []
            if bucket and len(picked) < size:
                picked.append(bucket.pop(0))
                progressed = True
        if not progressed:
            break
    return picked


def render_this_week_html(week: str, items: list[dict], remaining: int) -> str:
    rows = []
    for item in items:
        techs = ", ".join(item["techniques"])
        rows.append(
            "<article class='card'>"
            f"<p class='kicker'>{item['format']} · {techs} · {item['difficulty']}</p>"
            f"<p class='item-text'>{_escape(item['text'])}</p>"
            f"<p>{_escape(item['explanation'])}</p>"
            "<p class='fine'>Fictional example. Invented places and products only.</p>"
            "</article>"
        )
    body = "\n".join(rows) if rows else "<p>No new examples this week.</p>"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>This week's examples · Manipulation Detector</title>
  <link rel="stylesheet" href="css/app.css">
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header class="site-header">
    <p class="brand"><a href="index.html">Manipulation Detector</a></p>
    <nav aria-label="Primary">
      <a href="practice.html">Practice</a>
      <a href="daily.html">Daily drill</a>
      <a href="techniques.html">Techniques</a>
      <a href="this-week.html" aria-current="page">This week</a>
    </nav>
  </header>
  <main id="main">
    <h1>This week's examples</h1>
    <p>Week {week}. These items moved from the held-out pool into practice. Held-out remaining: {remaining}.</p>
    {body}
  </main>
  <footer>
    <p>Apolitical self-defense of attention. Technique, not politics. All examples are fictional.</p>
  </footer>
</body>
</html>
"""


def _escape(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def prepend_changelog(week: str, items: list[dict], remaining: int) -> str:
    existing = CHANGELOG_PATH.read_text(encoding="utf-8") if CHANGELOG_PATH.exists() else "# Changelog\n"
    lines = [
        f"## {week}",
        "",
        f"Moved {len(items)} held-out examples into the live this-week set. Held-out remaining: {remaining}.",
        "",
    ]
    for item in items:
        lines.append(f"- `{item['id']}` ({', '.join(item['techniques'])}): {item['text']}")
    lines.append("")
    block = "\n".join(lines) + "\n"
    if existing.startswith("# Changelog"):
        rest = existing[len("# Changelog") :].lstrip("\n")
        return "# Changelog\n\n" + block + rest
    return block + existing


def rotate(bank: dict, week: str, size: int = BATCH_SIZE) -> dict:
    held = [it for it in bank["items"] if it["split"] == "held_out"]
    if len(held) < size:
        return {
            "ok": False,
            "reason": "low_pool",
            "held_remaining": len(held),
            "needed": size,
            "week": week,
            "picked": [],
        }
    picked = pick_batch(held, size)
    picked_ids = {it["id"] for it in picked}
    for item in bank["items"]:
        if item["id"] in picked_ids:
            item["split"] = "live"
    remaining = sum(1 for it in bank["items"] if it["split"] == "held_out")
    return {
        "ok": True,
        "reason": "rotated",
        "held_remaining": remaining,
        "needed": size,
        "week": week,
        "picked": picked,
        "low_after": remaining < LOW_POOL,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Rotate weekly fictional examples")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--week", help="ISO week label, default: current UTC week")
    parser.add_argument("--size", type=int, default=BATCH_SIZE)
    parser.add_argument("--bank", type=Path, default=BANK_PATH)
    args = parser.parse_args(argv)

    week = args.week or iso_week(datetime.now(timezone.utc).date())
    bank = load_json(args.bank)
    result = rotate(bank, week, args.size)

    print(json.dumps({k: v for k, v in result.items() if k != "picked"}, indent=2))
    for item in result["picked"]:
        print(f"  {item['id']} {item['techniques'][0]} {item['text'][:72]}")

    if not result["ok"]:
        print("held-out pool cannot fill a weekly batch", file=sys.stderr)
        return 2

    if args.dry_run:
        print("dry-run: no files written")
        return 0

    dump_json(args.bank, bank)
    this_week = {
        "week": week,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "item_ids": [it["id"] for it in result["picked"]],
        "items": result["picked"],
        "held_out_remaining": result["held_remaining"],
    }
    dump_json(THIS_WEEK_PATH, this_week)
    CHANGELOG_PATH.write_text(
        prepend_changelog(week, result["picked"], result["held_remaining"]),
        encoding="utf-8",
    )
    SITE_THIS_WEEK.write_text(
        render_this_week_html(week, result["picked"], result["held_remaining"]),
        encoding="utf-8",
    )
    # Keep the site copy of the bank in sync for the static demo.
    site_bank = ROOT / "site" / "data" / "bank.json"
    site_bank.parent.mkdir(parents=True, exist_ok=True)
    dump_json(site_bank, bank)
    dump_json(ROOT / "site" / "data" / "this-week.json", this_week)
    print("wrote bank, this-week, changelog, and site copies")
    if result.get("low_after"):
        print("held-out pool is below the low-water mark", file=sys.stderr)
        # Still a successful rotation; the workflow opens an issue from the remaining count.
        print(f"::warning::held-out remaining {result['held_remaining']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
