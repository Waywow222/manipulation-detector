import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from rotate_weekly import pick_batch, rotate  # noqa: E402


class RotationTests(unittest.TestCase):
    def setUp(self):
        self.bank = json.loads((ROOT / "data" / "bank.json").read_text(encoding="utf-8"))

    def test_dry_pick_is_deterministic(self):
        held = [it for it in self.bank["items"] if it["split"] == "held_out"]
        a = [it["id"] for it in pick_batch(held, 7)]
        b = [it["id"] for it in pick_batch(held, 7)]
        self.assertEqual(a, b)
        self.assertEqual(len(a), 7)
        self.assertEqual(len(set(a)), 7)

    def test_rotate_moves_held_out_to_live(self):
        before = sum(1 for it in self.bank["items"] if it["split"] == "held_out")
        result = rotate(self.bank, "2026-W01", 7)
        self.assertTrue(result["ok"])
        after = sum(1 for it in self.bank["items"] if it["split"] == "held_out")
        self.assertEqual(after, before - 7)
        for item in result["picked"]:
            live = next(it for it in self.bank["items"] if it["id"] == item["id"])
            self.assertEqual(live["split"], "live")

    def test_low_pool_fails_safely(self):
        tiny = {
            "items": [
                {
                    "id": "md-001",
                    "text": "Millbrook notice about a delayed Glowbean crate",
                    "format": "headline",
                    "techniques": ["clean"],
                    "cues": [],
                    "explanation": "A bounded fictional notice with no scare language.",
                    "difficulty": "easy",
                    "fictional": True,
                    "split": "held_out",
                }
            ]
        }
        result = rotate(tiny, "2026-W01", 7)
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "low_pool")

    def test_cli_dry_run_writes_nothing(self):
        from rotate_weekly import main

        with tempfile.TemporaryDirectory() as tmp:
            bank_path = Path(tmp) / "bank.json"
            tw_path = Path(tmp) / "this-week.json"
            bank_path.write_text(json.dumps(self.bank), encoding="utf-8")
            before = bank_path.read_text(encoding="utf-8")
            code = main(
                [
                    "--dry-run",
                    "--week",
                    "2026-W01",
                    "--bank",
                    str(bank_path),
                    "--this-week",
                    str(tw_path),
                ]
            )
            self.assertEqual(code, 0)
            self.assertEqual(bank_path.read_text(encoding="utf-8"), before)
            self.assertFalse(tw_path.exists())

    def _cli_paths(self, tmp: str) -> dict[str, Path]:
        root = Path(tmp)
        site_dir = root / "site"
        (site_dir / "data").mkdir(parents=True)
        bank_path = root / "bank.json"
        tw_path = root / "this-week.json"
        changelog_path = root / "CHANGELOG.md"
        bank_path.write_text(json.dumps(self.bank), encoding="utf-8")
        changelog_path.write_text("# Changelog\n", encoding="utf-8")
        return {
            "bank": bank_path,
            "this_week": tw_path,
            "changelog": changelog_path,
            "site_dir": site_dir,
        }

    def _rotate_args(self, paths: dict[str, Path], week: str, *extra: str) -> list[str]:
        return [
            "--week",
            week,
            "--bank",
            str(paths["bank"]),
            "--this-week",
            str(paths["this_week"]),
            "--changelog",
            str(paths["changelog"]),
            "--site-dir",
            str(paths["site_dir"]),
            *extra,
        ]

    def test_second_run_same_week_is_noop(self):
        from rotate_weekly import main

        with tempfile.TemporaryDirectory() as tmp:
            paths = self._cli_paths(tmp)
            args = self._rotate_args(paths, "2026-W01")
            self.assertEqual(main(args), 0)
            held_after_first = sum(
                1
                for it in json.loads(paths["bank"].read_text(encoding="utf-8"))["items"]
                if it["split"] == "held_out"
            )
            bank_after_first = paths["bank"].read_bytes()
            week_after_first = paths["this_week"].read_bytes()
            changelog_after_first = paths["changelog"].read_text(encoding="utf-8")
            html_after_first = (paths["site_dir"] / "this-week.html").read_text(encoding="utf-8")

            self.assertEqual(main(args), 0)
            self.assertEqual(paths["bank"].read_bytes(), bank_after_first)
            self.assertEqual(paths["this_week"].read_bytes(), week_after_first)
            self.assertEqual(paths["changelog"].read_text(encoding="utf-8"), changelog_after_first)
            self.assertEqual(
                (paths["site_dir"] / "this-week.html").read_text(encoding="utf-8"),
                html_after_first,
            )
            self.assertEqual(changelog_after_first.count("## 2026-W01"), 1)
            held_after_second = sum(
                1
                for it in json.loads(paths["bank"].read_text(encoding="utf-8"))["items"]
                if it["split"] == "held_out"
            )
            self.assertEqual(held_after_second, held_after_first)

    def test_force_allows_second_rotation_same_week(self):
        from rotate_weekly import main

        with tempfile.TemporaryDirectory() as tmp:
            paths = self._cli_paths(tmp)
            held_before = sum(1 for it in self.bank["items"] if it["split"] == "held_out")
            self.assertEqual(main(self._rotate_args(paths, "2026-W01")), 0)
            self.assertEqual(main(self._rotate_args(paths, "2026-W01", "--force")), 0)
            held_after = sum(
                1
                for it in json.loads(paths["bank"].read_text(encoding="utf-8"))["items"]
                if it["split"] == "held_out"
            )
            self.assertEqual(held_after, held_before - 14)
            self.assertEqual(
                json.loads(paths["this_week"].read_text(encoding="utf-8"))["week"],
                "2026-W01",
            )


if __name__ == "__main__":
    unittest.main()
