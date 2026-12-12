"""Track absence by successful observation day, never by number of executions."""

from collections import defaultdict

from . import history, matching
from .geocoding import resolve


def cabinet_key(cabinet):
    return cabinet["game"] + ":" + cabinet.get("model", "")


def tick(clock, today):
    if not clock:
        return {"since": today, "checked": today, "days": 0}
    if today > clock["checked"]:
        clock["checked"] = today
        clock["days"] += 1
    return clock


def observe(state, batches, legacy, today):
    seen = state["sightings"]
    warnings = []
    for scope, rows in batches.items():
        prefix = scope + ":"
        previous = {k for k in seen if k.startswith(prefix)}
        if not rows:
            raise ValueError("Empty collection cannot replace a scope")
        if len(previous) >= 10 and len(rows) < len(previous) * 0.8:
            warnings.append(f"Large drop in {scope}: {len(previous)} to {len(rows)}")
        for sid, row in rows.items():
            key = prefix + sid
            history.enrich(row, legacy.get(key))
            old = seen.get(key, {})
            prior = old.get("record", {}).get("cabinets", [])
            current = {cabinet_key(c) for c in row["cabinets"]}
            pending = {}
            for cabinet in prior:
                tag = cabinet_key(cabinet)
                if tag in current:
                    continue
                clock = tick(old.get("pending", {}).get(tag), today)
                if clock["days"] < 7:
                    pending[tag] = clock
                    row["cabinets"].append(cabinet)
            row["cabinets"].sort(key=cabinet_key)
            seen[key] = {"record": row, "first": old.get("first", today)}
            if pending:
                seen[key]["pending"] = pending
            previous.discard(key)
        for key in previous:
            item = seen[key]
            item["missing"] = tick(item.get("missing"), today)
    return warnings


def materialize(state, curated, legacy, geocoders):
    reviews = matching.assign(state, legacy, curated)
    seen = state["sightings"]
    groups = defaultdict(list)
    for key in sorted(seen):
        groups[state["identities"][key]].append(key)
    result = defaultdict(list)
    for location_id, keys in sorted(groups.items()):
        country = keys[0].split(":")[1]
        if any(k.split(":")[1] != country for k in keys):
            raise ValueError(f"Cross-country identity collision: {location_id}")
        absent = all("missing" in seen[k] for k in keys)
        if absent and all(seen[k]["missing"]["days"] >= 30 for k in keys):
            reviews.append("Removal " + location_id)
            for key in keys:
                del seen[key]
            continue
        if not absent:
            for key in keys:
                if seen[key].get("missing", {}).get("days", 0) >= 7:
                    del seen[key]
            keys = [key for key in keys if key in seen]
        location = dict(id=location_id, country=country, sources={}, cabinets=[])
        # Current observations win over stale ones, then provider slug breaks ties.
        for key in sorted(keys, key=lambda k: "missing" in seen[k]):
            provider, _, sid = key.split(":")
            item = seen[key]
            row = item["record"]
            if provider in location["sources"]:
                raise ValueError(f"Multiple stores from {provider} for {location_id}")
            field = {"allnet": "storeId", "eamusement": "fdesc"}.get(provider, "id")
            location["sources"][provider] = {field: sid}
            for name in ("name", "address", "region", "city", "access", "openingHours"):
                if row.get(name):
                    labels = location.setdefault(name, {})
                    labels.setdefault(row["lang"], row[name].strip())
                    if name in row.get("romanized", {}):
                        labels.setdefault("ja-Latn", row["romanized"][name])
            if row.get("coordinates"):
                location.setdefault("coordinates", row["coordinates"])
            if row.get("link"):
                location.setdefault("links", {})[provider] = row["link"]
            for cabinet in row["cabinets"]:
                if cabinet not in location["cabinets"]:
                    location["cabinets"].append(cabinet)
        if "coordinates" not in location:
            for key in keys:
                record = seen[key]["record"]
                if (
                    record.get("historicalCoordinates")
                    and record.get("address") in location.get("address", {}).values()
                ):
                    location["coordinates"] = record["historicalCoordinates"]
                    break
        if "coordinates" not in location:
            address = next(iter(location.get("address", {}).values()), "")
            coords = resolve(country, address, state["geocoding"], geocoders)
            if coords:
                location["coordinates"] = coords
        location["cabinets"].sort(key=cabinet_key)
        result[country].append(location)
    return result, reviews
