"""Wire types for validated JSON. Omitted keys represent unknown values."""

import secrets
import string
from typing import Literal

from typing_extensions import NotRequired, TypedDict

Localized = dict[str, str]


def new_location_id(existing: set[str]) -> str:
    alphabet = string.ascii_letters + string.digits
    while True:
        candidate = "".join(secrets.choice(alphabet) for _ in range(8))
        if candidate not in existing:
            return candidate


class CabinetModel(TypedDict):
    id: str
    name: str


class Game(TypedDict):
    id: str
    name: str
    publisher: NotRequired[str]
    models: list[CabinetModel]


class Cabinet(TypedDict):
    game: str
    model: NotRequired[str]
    version: NotRequired[str]
    units: NotRequired[int]
    remarks: NotRequired[Localized]


class Coordinates(TypedDict):
    lat: float
    lng: float


class OptionalFields(TypedDict, total=False):
    region: Localized
    city: Localized
    address: Localized
    coordinates: Coordinates
    access: Localized
    openingHours: Localized
    links: dict[str, str]


class Location(OptionalFields):
    id: str
    country: str
    name: Localized
    cabinets: list[Cabinet]


class CollectedLocation(Location):
    sources: dict[str, dict[str, str]]


class Changes(OptionalFields, total=False):
    name: Localized


class Override(TypedDict):
    id: str
    set: NotRequired[Changes]
    remove: NotRequired[list[Literal[
        "region", "city", "address", "coordinates", "access", "openingHours", "links"
    ]]]
    addCabinets: NotRequired[list[Cabinet]]
    removeCabinets: NotRequired[list[Cabinet]]


class CatalogFile(TypedDict):
    path: str
    sha256: str


class Files(TypedDict):
    locations: CatalogFile
    games: CatalogFile


class Manifest(TypedDict):
    schemaVersion: Literal[1]
    updatedAt: str
    files: Files
