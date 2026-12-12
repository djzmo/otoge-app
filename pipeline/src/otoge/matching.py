import math
import re

from rapidfuzz.fuzz import ratio

from .geocoding import norm
from .models import new_location_id


def distance(a, b):
    if not a or not b:
        return math.inf
    x = math.radians(a["lat"])
    y = math.radians(b["lat"])
    z = math.radians(a["lng"] - b["lng"])
    h = math.sin((x - y) / 2) ** 2 + math.cos(x) * math.cos(y) * math.sin(z / 2) ** 2
    return 12742000 * math.asin(min(1, math.sqrt(h)))


def confidence(a, b, historical=False):
    names = ratio(norm(a["name"]), norm(b["name"]))
    left, right = [norm(r.get("address", "")) for r in (a, b)]
    addresses = ratio(left, right) if left and right else 0
    meters = distance(a.get("coordinates"), b.get("coordinates"))
    floors = [re.findall(r"\d+(?:階|f)", s) for s in (left, right)]
    conflict = all(floors) and floors[0] != floors[1]
    near = meters <= 80
    if not conflict and (meters <= 180 or math.isinf(meters)):
        if (
            names >= 92
            and (addresses >= 90 or near)
            or historical
            and names >= 75
            and near
        ):
            return 2
    if historical or near and names >= 50 or names >= 75 and addresses >= 68:
        return 1
    return 0


def assign(state, history, curated):
    ids = state["identities"]
    decisions = state["matches"]
    seen = state["sightings"]
    if any(action != "separate" for action in decisions.values()):
        raise ValueError("Use identities to confirm matches or separate to reject them")
    used = set(ids.values()) | {r["id"] for r in curated}
    reviews = []
    # Compare across providers only. Distinct branches of one chain may share a pin.
    groups = {}
    for key, entry in sorted(seen.items()):
        provider, country, _ = key.split(":")
        groups.setdefault((country, provider), {})[key] = entry["record"]
    for row in curated:
        groups.setdefault((row["country"], "curated"), {})["curated:" + row["id"]] = {
            **row,
            "name": next(iter(row["name"].values())),
            "address": next(iter(row.get("address", {}).values()), ""),
        }
    pairs = {}
    neighbors = {}
    for (country, p), left in groups.items():
        for (cc, q), right in groups.items():
            if country != cc or p >= q:
                continue
            for a, x in left.items():
                for b, y in right.items():
                    if a in ids and ids[a] == ids.get(b):
                        continue
                    pair = a + "|" + b
                    if decisions.get(pair) == "separate":
                        continue
                    prior = bool(history.get(a) and history[a] is history.get(b))
                    u, v = x.get("coordinates"), y.get("coordinates")
                    if u and v and not prior and abs(u["lat"] - v["lat"]) > 0.005:
                        continue
                    score = confidence(x, y, prior)
                    if score:
                        pairs[a, b] = score
                        neighbors.setdefault(a, set()).add(b)
                        neighbors.setdefault(b, set()).add(a)

    for (a, b), score in pairs.items():
        pair = a + "|" + b
        if (
            score == 2
            and len(neighbors[a]) == len(neighbors[b]) == 1
            and a in seen
            and b in seen
            and not (a in ids and b in ids)
        ):
            known = ids.get(a) or ids.get(b)
            if known is None or sum(i == known for i in ids.values()) == 1:
                ids[a] = ids[b] = known or new_location_id(used)
                used.add(ids[a])
                continue
        reviews.append("Match " + pair)
    for key in sorted(seen):
        if key not in ids:
            ids[key] = new_location_id(used)
            used.add(ids[key])
    return reviews
