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
            bank_path.write_text(json.dumps(self.bank), encoding="utf-8")
            before = bank_path.read_text(encoding="utf-8")
            code = main(["--dry-run", "--week", "2026-W01", "--bank", str(bank_path)])
            self.assertEqual(code, 0)
            self.assertEqual(bank_path.read_text(encoding="utf-8"), before)


if __name__ == "__main__":
    unittest.main()
