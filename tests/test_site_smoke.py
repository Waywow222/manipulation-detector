import json
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"


class _Collector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.scripts = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if "id" in data:
            self.ids.add(data["id"])
        if tag == "script" and "src" in data:
            self.scripts.append(data["src"])
        if tag == "link" and data.get("rel") == "stylesheet":
            self.links.append(data.get("href"))
        if tag == "a" and "href" in data:
            self.links.append(data["href"])


class SiteSmokeTests(unittest.TestCase):
    def test_pages_exist_and_have_landmarks(self):
        pages = ["index.html", "practice.html", "daily.html", "techniques.html", "this-week.html"]
        for name in pages:
            path = SITE / name
            self.assertTrue(path.exists(), name)
            html = path.read_text(encoding="utf-8")
            self.assertIn('lang="en"', html)
            self.assertIn("Skip to content", html)
            self.assertIn('name="viewport"', html)
            parser = _Collector()
            parser.feed(html)
            self.assertIn("main", parser.ids)

    def test_practice_and_daily_have_controls(self):
        for name in ("practice.html", "daily.html"):
            html = (SITE / name).read_text(encoding="utf-8")
            parser = _Collector()
            parser.feed(html)
            for needed in ("choices", "tokens", "feedback", "next", "item-text"):
                self.assertIn(needed, parser.ids, f"{name} missing {needed}")
            self.assertIn("js/app.js", parser.scripts)

    def test_css_and_js_exist(self):
        self.assertTrue((SITE / "css" / "app.css").exists())
        js = (SITE / "js" / "app.js").read_text(encoding="utf-8")
        self.assertIn("localStorage", js)
        self.assertIn("clean", js)

    def test_bank_json_is_valid_json(self):
        bank = json.loads((ROOT / "data" / "bank.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(bank["items"]), 150)

    def test_visual_aids_exist(self):
        cards = list((ROOT / "assets" / "cards").glob("*.svg"))
        self.assertEqual(len(cards), 6)
        self.assertTrue((ROOT / "assets" / "overview.html").exists())
        self.assertTrue((ROOT / "assets" / "overview.svg").exists())


if __name__ == "__main__":
    unittest.main()
