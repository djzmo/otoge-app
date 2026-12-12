import re
from urllib.parse import unquote, urljoin

from .common import combine, point

BASE = "https://location.am-all.net/alm/location"
COUNTRIES = {
    str(1000 + i): code
    for i, code in enumerate("JP TW HK SG MY KR TH ID MO US PH VN AU MM NZ".split())
}
GAMES = {
    "34": "project-diva-arcade",
    "58": "chunithm",
    "88": "ongeki",
    "90": "maimai",
    "96": "maimai-dx",
    "98": "maimai-dx",
    "104": "chunithm",
    "109": "chunithm",
}


def options(soup, name):
    return {
        opt["value"]
        for opt in soup.select(f'select[name="{name}"] option[value]:not([disabled])')
        if opt["value"].isdigit()
    }


def discover(client):
    top = client.get("https://location.am-all.net/alm/top", lang="en")
    games = options(top, "gm")
    if not games.intersection(GAMES):
        raise ValueError("Missing ALL.Net game selector")
    plan = {}
    for gm, game in GAMES.items():
        if gm not in games:
            continue
        soup = client.get(BASE, gm=gm, lang="en")
        countries = options(soup, "ct")
        if not countries.intersection(COUNTRIES):
            raise ValueError(f"Missing countries for {gm}")
        for ct in sorted(countries.intersection(COUNTRIES)):
            areas = sorted(options(soup, "at")) if ct == "1000" else [None]
            if not areas:
                raise ValueError("Missing Japan areas")
            for area in areas:
                plan.setdefault(COUNTRIES[ct], []).append(
                    (game, dict(gm=gm, lang="en", ct=ct, at=area))
                )
    return plan


def parse(soup, country, rows, game):
    heading = soup.select_one(".content_box.mb_20 > h3 > span")
    shops = soup.select("ul.store_list > li")
    if not shops and not re.search(
        "no (stores|locations|shops) (were )?found|該当する店舗はありません",
        soup.get_text(),
        re.I,
    ):
        raise ValueError("Unrecognized ALL.Net response")
    for shop in shops:
        button = shop.select_one('[onclick*="sid="]')
        link = re.search(r"""['"]([^'"]*sid=[^'"]+)['"]""", button["onclick"])[1]
        key = re.search(r"[?&]sid=([A-Za-z0-9_-]+)", link)[1]
        coords = re.search(r"@(-?[\d.]+),(-?[\d.]+)", unquote(str(shop)))
        address = shop.select_one(".store_address")
        row = dict(
            name=shop.select_one(".store_name").get_text(strip=True),
            lang="ja" if country == "JP" else "und",
            address=address.get_text(strip=True) if address else None,
            region=heading.get_text(strip=True)
            if heading and country == "JP"
            else None,
            coordinates=point(*coords.groups()) if coords else None,
            link=urljoin(BASE, link),
        )
        combine(rows, key, row, game)


def collect(client, country, plan):
    rows = {}
    for game, params in plan[country]:
        parse(client.get(BASE, **params), country, rows, game)
    return rows
