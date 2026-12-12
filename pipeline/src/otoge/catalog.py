import hashlib
import json

from .validate import check_locations, check_sources, game_index, read, validate


def write(path, value, compact=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    options = {"separators": (",", ":")} if compact else {"indent": 2}
    data = (
        json.dumps(
            value, ensure_ascii=False, sort_keys=True, allow_nan=False, **options
        )
        + "\n"
    )
    path.write_text(data, encoding="utf-8")


def records(root, folder):
    return [
        record
        for path in sorted((root / folder).glob("*.json"))
        for record in read(path)
    ]


def catalog(root):
    check_sources(root)
    changes = {row["id"]: row for row in records(root, "overrides")}
    rows = records(root, "collected") + records(root, "curated")
    for row in rows:
        row.pop("sources", None)
        patch = changes.get(row["id"], {})
        row.update(patch.get("set", {}))
        for name in patch.get("remove", []):
            del row[name]
        for cabinet in patch.get("removeCabinets", []):
            row["cabinets"].remove(cabinet)
        row["cabinets"].extend(patch.get("addCabinets", []))
    validate("locations", rows)
    games = read(root / "games.json")
    check_locations(rows, game_index(games))
    return {"locations": sorted(rows, key=lambda row: row["id"]), "games": games}


def export(root, output, updated_at):
    files = {}
    bundle = catalog(root)
    if not bundle["locations"]:
        raise ValueError("Refusing to publish an empty catalog")
    for name, items in bundle.items():
        path = output / (name + ".json")
        write(path, items, compact=True)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        filename = f"{name}.{digest[:16]}.json"
        path.replace(output / filename)
        files[name] = {"path": filename, "sha256": digest}
    manifest = dict(schemaVersion=1, updatedAt=updated_at, files=files)
    validate("manifest", manifest)
    write(output / "manifest.json", manifest)
    return len(bundle["locations"])
