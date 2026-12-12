"""Validate catalog files offline against the repository's v1 schemas."""

import json
from pathlib import Path

import langcodes
import pycountry
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[3]
FORMATS = FormatChecker()


@FORMATS.checks("bcp47")
def language(tag):
    return not isinstance(tag, str) or langcodes.tag_is_valid(tag)


@FORMATS.checks("iso-country")
def country(code):
    return not isinstance(code, str) or pycountry.countries.get(alpha_2=code) is not None


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def validators():
    schemas = {}
    registry = Registry()
    for path in (ROOT / "schemas").glob("*.schema.json"):
        schema = read(path)
        Draft202012Validator.check_schema(schema)
        registry = registry.with_resource(schema["$id"], Resource.from_contents(schema))
        schemas[path.name.split(".")[0]] = schema
    return {
        key: Draft202012Validator(schema, registry=registry, format_checker=FORMATS)
        for key, schema in schemas.items()
    }


SCHEMAS = validators()


def validate(kind, value):
    SCHEMAS[kind].validate(value)


def unique(items, label):
    ids = [item["id"] for item in items]
    if len(set(ids)) != len(ids):
        raise ValueError(f"Duplicate {label} ID")
    return set(ids)


def game_index(games):
    validate("games", games)
    unique(games, "game")
    return {g["id"]: unique(g["models"], g["id"]) for g in games}


def check_cabinets(cabinets, models):
    for cabinet in cabinets:
        game = cabinet["game"]
        if game not in models:
            raise ValueError(f"Unknown game: {game}")
        if "model" in cabinet and cabinet["model"] not in models[game]:
            raise ValueError(f"Unknown model for {game}: {cabinet['model']}")


def check_locations(records, models):
    unique(records, "location")
    for record in records:
        check_cabinets(record["cabinets"], models)


def check_override(change, original, models):
    edits = change.get("set", {})
    for field in change.get("remove", []):
        if field in edits or field not in original:
            raise ValueError(f"Conflicting or stale removal: {field}")
    added = change.get("addCabinets", [])
    removed = change.get("removeCabinets", [])
    check_cabinets(added + removed, models)
    for cabinet in removed:
        if cabinet not in original["cabinets"]:
            raise ValueError(f"Missing cabinet: {cabinet}")
    for cabinet in added:
        if cabinet in original["cabinets"]:
            raise ValueError(f"Cabinet already present: {cabinet}")


def check_sources(root):
    models = game_index(read(root / "games.json"))
    records = []
    collected = {}
    for folder, kind in [("collected", "collected"), ("curated", "locations")]:
        for path in (root / folder).glob("*.json"):
            rows = read(path)
            validate(kind, rows)
            for row in rows:
                if row["country"] != path.stem:
                    raise ValueError(f"Country mismatch in {path}: {row['id']}")
                if folder == "collected":
                    collected[row["id"]] = row
            records.extend(rows)
    check_locations(records, models)
    for path in (root / "overrides").glob("*.json"):
        changes = read(path)
        validate("overrides", changes)
        unique(changes, "override")
        for change in changes:
            original = collected.get(change["id"])
            if not original or original["country"] != path.stem:
                raise ValueError(f"Unknown collected target in {path}: {change['id']}")
            check_override(change, original, models)


if __name__ == "__main__":
    check_sources(ROOT / "data")
    print("Source catalog validated.")
