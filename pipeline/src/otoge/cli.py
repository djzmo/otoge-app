"""Run from pipeline/: PYTHONPATH=src python -m otoge.cli ..."""

import argparse
import shutil
import tempfile
from datetime import datetime, timezone
from functools import partial
from pathlib import Path
from zoneinfo import ZoneInfo

from jsonschema import ValidationError

from . import history
from .catalog import catalog, export, records, write
from .geocoding import Local
from .lifecycle import materialize, observe
from .sources import allnet, eamusement
from .sources.common import Client
from .validate import ROOT, check_cabinets, game_index, read, validate

DATA = ROOT / "data"
STATE = ("identities", "sightings", "matches", "geocoding")
REPORT = ROOT / "pipeline/dist/review.md"


def collect(providers, country, models):
    batches = {}
    failures = []
    for provider in providers:
        client = Client()
        try:
            if provider == "allnet":
                plan = allnet.discover(client)
                countries = sorted(plan)
                existing = read(DATA / "state/sightings.json")
                for cc in countries.copy():
                    planned = {game for game, _ in plan[cc]}
                    known = {
                        cabinet["game"]
                        for key, item in existing.items()
                        if key.startswith("allnet:" + cc + ":")
                        for cabinet in item["record"]["cabinets"]
                    }
                    if known - planned:
                        failures.append(
                            f"allnet:{cc}: missing game selectors {sorted(known - planned)}"
                        )
                        countries.remove(cc)
                fetch = partial(allnet.collect, client, plan=plan)
            else:
                countries = ["JP"]
                fetch = partial(eamusement.collect, client)
            if country and country not in countries:
                raise ValueError(f"No coverage for {country}")
        except Exception as exc:
            failures.append(f"{provider}: {exc}")
            continue
        for cc in countries:
            if country and cc != country:
                continue
            scope = provider + ":" + cc
            try:
                rows = fetch(cc)
                if not rows:
                    raise ValueError("No stores returned")
                for sid, row in rows.items():
                    if ":" in sid or not row["cabinets"]:
                        raise ValueError("Invalid store record")
                    check_cabinets(row["cabinets"], models)
                    sample = dict(id="1234abcd", country=cc, cabinets=row["cabinets"])
                    for field in (
                        "name",
                        "region",
                        "address",
                        "openingHours",
                        "access",
                    ):
                        if row.get(field):
                            sample[field] = {row["lang"]: row[field]}
                    if row.get("coordinates"):
                        sample["coordinates"] = row["coordinates"]
                    if row.get("link"):
                        sample["links"] = {provider: row["link"]}
                    validate("location", sample)
                batches[scope] = rows
                print(scope, len(rows), "stores")
            except Exception as exc:
                failures.append(f"{scope}: {exc}")
    return batches, failures


def reconcile(root, batches, legacy, today, geocoders):
    state = {key: read(root / "state" / (key + ".json")) for key in STATE}
    untracked = {row["id"] for row in records(root, "collected")} - set(
        state["identities"].values()
    )
    if untracked and batches:
        raise ValueError("Untracked collected IDs; reconcile state before collection")
    covered = {":".join(key.split(":")[:2]) for key in state["sightings"]}
    warnings = observe(state, batches, legacy, today)
    warnings.extend("New coverage " + scope for scope in sorted(set(batches) - covered))
    rows, reviews = materialize(state, records(root, "curated"), legacy, geocoders)
    previous = {row["id"] for row in records(root, "collected")}
    if not previous and batches:
        reviews.append("First migration: verify provider coverage and matching")
    for path in (root / "collected").glob("*.json"):
        if path.stem not in rows:
            if previous.intersection(r["id"] for r in read(path)):
                reviews.append("Empty country " + path.stem)
            rows[path.stem] = []
    current = {r["id"] for group in rows.values() for r in group}
    if previous - current:
        reviews.append(f"{len(previous - current)} location removals require approval")
    for country, items in rows.items():
        write(root / "collected" / (country + ".json"), items)
    for key, value in state.items():
        write(root / "state" / (key + ".json"), value)
    return warnings + reviews


def update(
    data, batches, legacy, today, geocoders, allow_conflicts=False, full_run=False
):
    # Stage the entire proposal before touching tracked files.
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "data"
        shutil.copytree(data, root)
        reviews = reconcile(root, batches, legacy, today, geocoders)
        if full_run:
            coverage = read(root / "coverage.json")
            for provider in {key.split(":")[0] for key in batches}:
                countries = sorted(
                    key.split(":")[1]
                    for key in batches
                    if key.startswith(provider + ":")
                )
                if provider not in coverage:
                    reviews.append(
                        f"Verify initial full collection for {provider}: {countries}"
                    )
                    coverage[provider] = countries
            write(root / "coverage.json", coverage)
        try:
            catalog(root)
        except (ValueError, ValidationError) as exc:
            if not allow_conflicts:
                raise
            reviews.append("Validation blocked: " + str(exc)[:500])
        if full_run:
            shutil.copyfile(root / "coverage.json", data / "coverage.json")
        for folder in ("state", "collected"):
            for path in (root / folder).glob("*.json"):
                dest = data / folder / path.name
                if not dest.exists() or path.read_bytes() != dest.read_bytes():
                    shutil.copyfile(path, dest)
        return reviews


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["collect", "validate", "export", "rebuild"])
    parser.add_argument(
        "--review-conflicts",
        action="store_true",
        help="Stage invalid proposals for manual PR review only",
    )
    parser.add_argument("--provider", choices=["allnet", "eamusement"])
    parser.add_argument("--country", type=str.upper)
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    if args.action == "validate":
        print(len(catalog(DATA)["locations"]), "valid locations")
        return
    if args.action == "export":
        print(
            export(DATA, ROOT / "_site/data/v1", now.isoformat()), "exported locations"
        )
        return
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.unlink(missing_ok=True)
    providers = [args.provider] if args.provider else ["allnet", "eamusement"]
    batches, failures = {}, []
    if args.action == "collect":
        batches, failures = collect(
            providers, args.country, game_index(read(DATA / "games.json"))
        )
        for failure in failures:
            print("Preserving previous data:", failure)
        if not batches:
            raise SystemExit("No successful batches")
    reviews = update(
        DATA,
        batches,
        history.load(),
        now.astimezone(ZoneInfo("Asia/Tokyo")).date().isoformat(),
        [Local(read(DATA / "geocoding.json"))],
        allow_conflicts=args.review_conflicts,
        full_run=bool(batches) and not args.country and not failures,
    )
    if reviews or failures:
        REPORT.write_text(
            "Human review required:\n"
            + "".join("- " + msg + "\n" for msg in reviews + failures)
        )
        print(REPORT.read_text())
    print("Validated", len(batches), "batches.")


if __name__ == "__main__":
    main()
