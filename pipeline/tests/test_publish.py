import shutil
import tempfile
import unittest
from pathlib import Path

from bs4 import BeautifulSoup
from otoge.catalog import write
from otoge.publish import build, coverage
from otoge.validate import ROOT, read


class PublishingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.root = self.base / "inputs"
        shutil.copytree(ROOT / "schemas/examples", self.root)
        write(self.root / "coverage.json", {"allnet": ["JP"], "eamusement": ["JP"]})

    def test_gate_checks_verified_and_present_providers(self):
        write(self.root / "coverage.json", {"eamusement": ["JP"]})
        with self.assertRaisesRegex(ValueError, "allnet"):
            build(self.root, self.base / "site")
        self.assertFalse((self.base / "site").exists())
        write(self.root / "coverage.json", {"allnet": ["TW"], "eamusement": ["JP"]})
        self.assertEqual(coverage(self.root)[1], ["allnet"])
        build(self.root, self.base / "preview", preview=True)
        self.assertIn(
            "Awaiting verification", (self.base / "preview/index.html").read_text()
        )

    def test_retention_dedup_and_replay(self):
        previous = None
        releases = []
        for index, version in enumerate(["A", "B", "B", "C", "D"]):
            path = self.root / "curated/JP.json"
            rows = read(path)
            rows[0]["name"]["en"] = version
            write(path, rows)
            site = self.base / str(index)
            build(self.root, site, previous)
            previous = site / "data/v1"
            releases.append(read(previous / "manifest.json"))
            for page in [site / "index.html", site / "data/index.html"]:
                soup = BeautifulSoup(page.read_text(), "html.parser")
                for anchor in soup.select("a[href]"):
                    self.assertTrue((page.parent / anchor["href"]).is_file())
        self.assertEqual(releases[1], releases[2])
        self.assertEqual(read(previous / "releases.json"), releases[2:][::-1])
        self.assertEqual(len(list(previous.glob("locations.*.json"))), 3)
        self.assertEqual(len(list(previous.glob("games.*.json"))), 1)
        (previous / releases[2]["files"]["locations"]["path"]).write_text("bad")
        with self.assertRaisesRegex(ValueError, "Corrupt"):
            build(self.root, self.base / "broken", previous)

    def test_web_owns_root_but_not_data(self):
        web = self.base / "web"
        web.mkdir()
        (web / "index.html").write_text("React")
        site = self.base / "site"
        build(self.root, site, web=web)
        self.assertEqual((site / "index.html").read_text(), "React")
        self.assertIn("Arcade catalog", (site / "data/index.html").read_text())
        self.assertFalse((site / "data/state").exists())
        self.assertFalse((site / "data/collected").exists())
