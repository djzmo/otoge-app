import time

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class Client:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers["User-Agent"] = (
            "otoge.app/3 (+https://github.com/djzmo/otoge-app)"
        )
        self.session.mount(
            "https://",
            HTTPAdapter(
                max_retries=Retry(
                    total=2,
                    backoff_factor=2,
                    status_forcelist=(429, 500, 502, 503, 504),
                )
            ),
        )

    def get(self, url, **params):
        time.sleep(0.45)
        response = self.session.get(url, params=params, timeout=(8, 25))
        response.raise_for_status()
        return BeautifulSoup(response.content.decode("utf-8"), "html.parser")


def point(lat, lng):
    if lat in (None, "") or lng in (None, ""):
        return None
    lat, lng = float(lat), float(lng)
    if not (-90 <= lat <= 90 and -180 <= lng <= 180):
        raise ValueError("Invalid coordinates")
    if lat or lng:
        return dict(lat=lat, lng=lng)


def combine(rows, key, row, game, model=None):
    if not key or not row["name"].strip():
        raise ValueError("Missing store identifier or name")
    item = rows.setdefault(
        key,
        {
            **{
                k: v
                for k, v in row.items()
                if v and (not isinstance(v, str) or v.strip())
            },
            "cabinets": [],
        },
    )
    cabinet = {"game": game}
    if model:
        cabinet["model"] = model
    if cabinet not in item["cabinets"]:
        item["cabinets"].append(cabinet)
