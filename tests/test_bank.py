import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate_bank import validate_bank  # noqa: E402


class BankTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "data" / "bank.json").read_text(encoding="utf-8"))

    def test_schema_and_content_rules(self):
        errors = validate_bank(self.bank)
        self.assertEqual(errors, [])

    def test_minimum_size_and_clean_share(self):
        items = self.bank["items"]
        self.assertGreaterEqual(len(items), 150)
        clean = sum(1 for it in items if it["techniques"] == ["clean"])
        self.assertGreaterEqual(clean / len(items), 0.20)
        self.assertLessEqual(clean / len(items), 0.35)

    def test_all_fictional(self):
        self.assertTrue(all(it["fictional"] is True for it in self.bank["items"]))

    def test_held_out_exists(self):
        held = [it for it in self.bank["items"] if it["split"] == "held_out"]
        self.assertGreaterEqual(len(held), 21)


if __name__ == "__main__":
    unittest.main()
