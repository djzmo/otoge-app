import hashlib
import shutil
import tempfile
import unittest
from pathlib import Path

from jsonschema import ValidationError

from otoge.models import new_location_id
from otoge.validate import (
    ROOT, check_locations, check_override, check_sources, game_index, read, validate,
)

EXAMPLES = ROOT / "schemas/examples"


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.rows = read(EXAMPLES / "locations.json")
        self.models = game_index(read(EXAMPLES / "games.json"))

    def test_sources_and_public_files(self):
        check_sources(EXAMPLES)
        validate("locations", self.rows)
        check_locations(self.rows, self.models)
        manifest = read(EXAMPLES / "manifest.json")
        validate("manifest", manifest)
        for name, entry in manifest["files"].items():
            content = (EXAMPLES / f"{name}.json").read_bytes()
            self.assertEqual(entry["path"], f"{name}.{entry['sha256'][:16]}.json")
            self.assertEqual(hashlib.sha256(content).hexdigest(), entry["sha256"])

    def test_private_fields_never_publish(self):
        with self.assertRaises(ValidationError):
            validate("locations", read(EXAMPLES / "collected/JP.json"))
        with self.assertRaises(ValidationError):
            validate("collected", self.rows)

    def test_country_and_override_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "data"
            shutil.copytree(EXAMPLES, root)
            source = root / "collected/JP.json"
            misplaced = source.rename(root / "collected/US.json")
            with self.assertRaisesRegex(ValueError, "Country mismatch"):
                check_sources(root)
            misplaced.unlink()
            with self.assertRaisesRegex(ValueError, "Unknown collected target"):
                check_sources(root)

    def test_location(self):
        location = self.rows[1]
        validate("location", dict(location, id=new_location_id(set())))
        for patch in [
            {"id": "short"}, {"country": "ZZ"}, {"name": {"en_US": "Test"}},
            {"name": {"invalid": "Test"}}, {"name": {}}, {"city": None},
            {"coordinates": {"lat": 1}}, {"coordinates": {"lat": 91, "lng": 0}},
            {"links": {"store": "javascript:alert(1)"}},
            {"cabinets": [{"game": "chunithm", "units": 0}]},
        ]:
            with self.subTest(patch=patch), self.assertRaises(ValidationError):
                validate("location", location | patch)

    def test_cross_references(self):
        for cabinet in [{"game": "unknown"}, {"game": "chunithm", "model": "lightning"}]:
            with self.assertRaises(ValueError):
                check_locations([self.rows[0] | {"cabinets": [cabinet]}], self.models)
        with self.assertRaises(ValueError):
            check_locations(self.rows + self.rows, self.models)

    def test_override_conflicts(self):
        row = self.rows[0]
        for patch in [{}, {"set": {"id": "aaaa1111"}}, {"remove": ["country"]}]:
            with self.assertRaises(ValidationError):
                validate("override", {"id": row["id"], **patch})
        with self.assertRaises(ValueError):
            check_override({"set": {"city": row["city"]}, "remove": ["city"]}, row, self.models)
        with self.assertRaises(ValueError):
            check_override({"removeCabinets": [{"game": "beatmania-iidx"}]}, row, self.models)
