import unittest
from copy import deepcopy
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from bs4 import BeautifulSoup
from otoge.catalog import catalog, export, write
from otoge.cli import STATE, collect, update
from otoge.geocoding import Local, resolve
from otoge.lifecycle import materialize, observe
from otoge.sources import allnet, eamusement
from otoge.validate import ROOT, read


def row(name="Arcade", games=("chunithm",), **extra):
    return dict(
        name=name,
        lang="ja",
        address=extra.pop("address", "Tokyo 1-2"),
        cabinets=[{"game": g} for g in games],
        **extra,
    )


class PipelineTest(unittest.TestCase):
    def setUp(self):
        self.state = {k: {} for k in STATE}

    def step(self, day, stores, scope="allnet:JP"):
        observe(
            self.state,
            {scope: deepcopy(stores)},
            {},
            str(date(2026, 1, 1) + timedelta(days=day)),
        )
        return materialize(self.state, [], {}, [])

    def test_absence_clocks_and_recovery(self):
        both = {"1": row(games=("chunithm", "ongeki")), "2": row("Elsewhere")}
        self.step(0, both)
        for i in range(1, 8):
            rows, _ = self.step(i, {"1": row()})
        self.assertEqual(sum(len(r["cabinets"]) for r in rows["JP"]), 3)
        self.step(7, {"1": row()})
        self.step(8, {"9": row("Other")}, "allnet:TW")
        self.assertEqual(self.state["sightings"]["allnet:JP:2"]["missing"]["days"], 6)
        rows, _ = self.step(9, {"1": row()})
        self.assertEqual(sum(len(r["cabinets"]) for r in rows["JP"]), 2)
        for i in range(10, 32):
            rows, reviews = self.step(i, {"1": row()})
        self.assertEqual(len(rows["JP"]), 2)
        rows, reviews = self.step(32, {"1": row()})
        self.assertEqual(len(rows["JP"]), 1)
        self.assertTrue(reviews[0].startswith("Removal"))
        original = self.state["identities"]["allnet:JP:2"]
        rows, _ = self.step(33, both)
        self.assertIn(original, [r["id"] for r in rows["JP"]])

    def test_match_and_curated_review(self):
        self.step(0, {"1": row()})
        rows, _ = self.step(1, {"2": row(games=("jubeat",))}, "eamusement:JP")
        self.assertEqual(len(rows["JP"]), 1)
        self.assertEqual(len(rows["JP"][0]["cabinets"]), 2)
        _, reviews = materialize(
            self.state,
            [
                dict(
                    id="abcdefgh",
                    country="JP",
                    name={"ja": "Arcade"},
                    address={"en": "Tokyo 1-2"},
                )
            ],
            {},
            [],
        )
        self.assertTrue(reviews)
        self.assertNotIn("abcdefgh", self.state["identities"].values())

    def test_ambiguous(self):
        self.step(0, {"1": row(), "2": row()})
        rows, reviews = self.step(1, {"3": row()}, "eamusement:JP")
        self.assertEqual(len(rows["JP"]), 3)
        self.assertEqual(len(reviews), 2)

    def test_cache(self):
        local = Local([dict(country="JP", address="Tokyo 1-2", lat=35, lng=139)])
        cache = {}
        self.assertEqual(
            resolve("JP", "Tokyo １丁目２", cache, [local]),
            resolve("JP", "Tokyo 1-2", cache, []),
        )
        self.assertTrue(cache)
        self.assertIsNone(resolve("JP", "Tokyo 12", cache, [local]))

    def test_migration_export_and_replay(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in STATE:
                write(root / "state" / (name + ".json"), {})
            (root / "collected").mkdir()
            write(root / "games.json", read(ROOT / "data/games.json"))
            legacy = {
                "allnet:JP:1": dict(
                    storeName="Arcade", address="Tokyo 1-2", lat=35, lng=139
                ),
                "allnet:JP:2": {},
            }

            def run(day):
                return update(root, {"allnet:JP": {"1": row()}}, legacy, day, [])

            self.assertTrue(run("2026-01-01"))
            rows = catalog(root)["locations"]
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["coordinates"]["lat"], 35)
            self.assertNotIn("sources", rows[0])
            before = {p: p.read_bytes() for p in root.rglob("*.json")}
            self.assertFalse(run("2026-01-02"))
            self.assertTrue(all(p.read_bytes() == data for p, data in before.items()))
            self.assertEqual(export(root, root / "out", "2026-01-01T01:23:45Z"), 1)

    def test_overrides(self):
        rows = catalog(ROOT / "schemas/examples")["locations"]
        changed = next(r for r in rows if r["id"] == "x7Kp2mQ9")
        self.assertNotIn("openingHours", changed)
        self.assertEqual(changed["coordinates"]["lat"], 35.6901)
        self.assertEqual(len(changed["cabinets"]), 2)

    def test_allnet_markup(self):
        soup = BeautifulSoup(
            """<ul class=store_list><li><span class=store_name>A</span>
          <button onclick="go('/alm/detail?gm=96&amp;sid=101')"></button>
          <button onclick="go('//maps.google.com/?q=A@35.1,139.2')"></button></li></ul>""",
            "html.parser",
        )
        rows = {}
        allnet.parse(soup, "JP", rows, "maimai-dx")
        self.assertEqual(rows["101"]["coordinates"]["lng"], 139.2)
        with self.assertRaises(ValueError):
            allnet.parse(
                BeautifulSoup("maintenance", "html.parser"), "JP", rows, "maimai-dx"
            )

    def test_eamusement_pages(self):
        def get(url, **params):
            page = params["page"]
            return BeautifulSoup(
                f"""<input id=id_page value={page}><input id=id_pref value=JP-01>
              <input id=id_gkey value=IIDX><div class=cl_search_result>2件</div>
              <div class=cl_shop_bloc data-name="Arcade" data-address="Street" data-fdesc="{page}"></div>""",
                "html.parser",
            )

        client = SimpleNamespace(
            get=get,
            session=SimpleNamespace(cookies=SimpleNamespace(set=lambda *a: None)),
        )
        with (
            patch.object(eamusement, "GAMES", {"IIDX": ("beatmania-iidx",)}),
            patch.object(eamusement, "PREFS", ["北海道"]),
        ):
            self.assertEqual(len(eamusement.collect(client, "JP")), 2)

    def test_provider_country_failure_isolated(self):
        plan = {"JP": [], "TW": []}

        def fake(client, cc, plan):
            if cc == "JP":
                raise ValueError("maintenance")
            return {"12": row()}

        with (
            patch("otoge.cli.allnet.discover", return_value=plan),
            patch("otoge.cli.allnet.collect", side_effect=fake),
            patch("otoge.cli.read", return_value={}),
        ):
            batches, failures = collect(["allnet"], None, {"chunithm": set()})
        self.assertEqual(set(batches), {"allnet:TW"})
        self.assertEqual(failures, ["allnet:JP: maintenance"])

    def test_merged_store_does_not_revive_expired_source(self):
        self.step(0, {"1": row()})
        self.step(0, {"2": row(games=("jubeat",))}, "eamusement:JP")
        for day in range(1, 9):
            self.step(day, {"3": row("Unrelated", address="Osaka")})
        rows, _ = self.step(
            9, {"4": row("Remote", address="Hokkaido")}, "eamusement:JP"
        )
        arcade = next(r for r in rows["JP"] if r["name"]["ja"] == "Arcade")
        self.assertEqual(arcade["cabinets"], [{"game": "jubeat"}])
