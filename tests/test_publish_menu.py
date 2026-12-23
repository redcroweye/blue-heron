import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from publish_menu import prepare, validate

ROOT = Path(__file__).resolve().parents[1]


class MenuTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.data = Path(self.temp.name)
        self.original = json.loads((ROOT / "data/menu-archive/before-2026-12-23.json").read_text())["sections"]
        self.new = json.loads((ROOT / "data/menu.json").read_text())
        (self.data / "menu.json").write_text(json.dumps(self.original))
    def tearDown(self):
        self.temp.cleanup()
    def test_dry_run_and_archive(self):
        self.assertIn("Would archive", prepare(self.new, "2026-12-23", data=self.data))
        self.assertFalse((self.data / "menu-archive").exists())
        prepare(self.new, "2026-12-23", True, data=self.data)
        records = list((self.data / "menu-archive").glob("*.json"))
        self.assertEqual(len(records), 1)
        self.assertEqual(json.loads(records[0].read_text())["sections"], self.original)
        self.assertEqual(json.loads((self.data / "menu.json").read_text()), self.new)
        self.assertIn("No changes", prepare(self.new, "2026-12-23", True, data=self.data))
        self.assertEqual(len(list((self.data / "menu-archive").glob("*.json"))), 1)
    def test_follow_on(self):
        prepare(self.new, "2026-12-23", True, data=self.data)
        next_menu = copy.deepcopy(self.new)
        next_menu[0]["items"][0]["price"] = "$20"
        prepare(next_menu, "2027-02-01", True, data=self.data)
        old = json.loads((self.data / "menu-archive/2026-12-23.json").read_text())
        self.assertEqual(old["sections"], self.new)
    def test_reject_partial_invalid_duplicate_and_price(self):
        for v in ([], self.new[:1], [{"title": "Sides", "items": []}]):
            with self.assertRaises(ValueError): validate(v)
        bad = copy.deepcopy(self.new)
        bad[0]["items"][0]["price"] = "unknown"
        with self.assertRaises(ValueError): validate(bad)
        bad = copy.deepcopy(self.new)
        bad[0]["items"].append(copy.deepcopy(bad[0]["items"][0]))
        with self.assertRaises(ValueError): validate(bad)
        self.assertFalse((self.data / "menu-archive").exists())
    def test_current_photo_count(self):
        self.assertEqual(sum(len(s["items"]) for s in validate(self.new)), 22)
        self.assertEqual([len(x["items"]) for x in self.new], [7,9,6])


if __name__ == "__main__":
    unittest.main()
