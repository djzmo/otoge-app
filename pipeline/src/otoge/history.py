"""Read v1 as evidence only; historical records never seed the catalog."""

import json
import subprocess

from .geocoding import norm
from .sources.common import point

BASELINE = "2f9708e9bc1e5dec830e9d26ffe1a311099a3e83"


def load():
    def git(*args):
        return subprocess.check_output(["git", *args], text=True)

    index = {}
    for path in git("ls-tree", "-r", "--name-only", BASELINE, "data").splitlines():
        if not path.endswith(".json"):
            continue
        for row in json.loads(git("show", BASELINE + ":" + path)):
            for provider, field in [
                ("allnet", "allNetSid"),
                ("eamusement", "eAmusementFdesc"),
            ]:
                sid = row["context"].get(field)
                if sid:
                    key = f"{provider}:{row['country']}:{sid}"
                    index[key] = row if key not in index else None
    return index


def enrich(row, old):
    if not old:
        return

    def same(field, legacy):
        value = norm(row.get(field, ""))
        return value and value == norm(old.get(legacy, ""))

    if (
        same("address", "address")
        and same("name", "storeName")
        and "coordinates" not in row
    ):
        coords = point(old.get("lat"), old.get("lng"))
        if coords:
            row["historicalCoordinates"] = coords
    if row["lang"] == "ja":
        for field, legacy in [
            ("name", "storeName"),
            ("address", "address"),
            ("region", "area"),
        ]:
            alternate = old.get("alternate" + legacy[0].upper() + legacy[1:])
            if alternate and alternate.strip() and same(field, legacy):
                row.setdefault("romanized", {})[field] = alternate
