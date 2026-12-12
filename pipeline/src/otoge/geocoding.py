"""Exact local address lookup. Only cache coordinates cleared for redistribution."""

import re
import unicodedata
from functools import lru_cache
from typing import Protocol

from .sources.common import point


@lru_cache(maxsize=50000)
def norm(value):
    value = unicodedata.normalize("NFKC", value).casefold()
    value = re.sub(r"(?<=\d)(?:丁目|番地?|号|[-‐ー−\s]+)(?=\d)", "-", value)
    return "".join(c for c in value if c.isalnum() or c == "-")


class Geocoder(Protocol):
    def lookup(self, country: str, address: str) -> dict | None: ...


class Local:
    def __init__(self, entries):
        self.index = {}
        for item in entries:
            key = (item["country"], norm(item["address"]))
            coords = point(item["lat"], item["lng"])
            if key in self.index and self.index[key] != coords:
                raise ValueError(f"Ambiguous local coordinates: {key}")
            self.index[key] = coords

    def lookup(self, country, address):
        return self.index.get((country, norm(address)))


def resolve(country, address, cache, providers):
    if not norm(address):
        return None
    key = country + ":" + norm(address)
    if key not in cache:
        for provider in providers:
            coords = provider.lookup(country, address)
            if coords:
                cache[key] = coords
                break
    return cache.get(key)
