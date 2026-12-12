import re

from .common import combine, point

BASE = "https://p.eagate.573.jp/game/facility/search/p/"
GAMES = {
    "IIDX": ("beatmania-iidx",),
    "IIDX_LN": ("beatmania-iidx", "lightning"),
    "SDVX": ("sound-voltex",),
    "SDVX_VM": ("sound-voltex", "valkyrie"),
    "DDR": ("dance-dance-revolution",),
    "DDR20TH": ("dance-dance-revolution", "20th-anniversary"),
    "DAN": ("dancerush-stardom",),
    "GITADORADM": ("gitadora-drummania",),
    "GITADORAGF": ("gitadora-guitarfreaks",),
    "JUBEAT": ("jubeat",),
    "PMSP": ("pop-n-music",),
    "MUSECA": ("museca",),
    "REFLECC": ("reflec-beat",),
}
PREFS = "北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県".split()


def collect(client, country):
    if country != "JP":
        raise ValueError(country)
    client.session.cookies.set("facility_dspcount", "50")
    rows = {}
    for game, definition in GAMES.items():
        print("eamusement", game, flush=True)
        for index, region in enumerate(PREFS, 1):
            pref = f"JP-{index:02}"
            seen = set()
            page = 1
            while True:
                soup = client.get(
                    BASE + "list.html", finder="area", gkey=game, pref=pref, page=page
                )
                for field, want in (
                    ("gkey", game),
                    ("pref", pref),
                    ("page", str(page)),
                ):
                    if soup.select_one("#id_" + field)["value"] != want:
                        raise ValueError(f"Unexpected response {game} {pref} {page}")
                if page == 1 and "店舗が見つかりませんでした" in soup.get_text():
                    break
                total = int(
                    re.match(
                        r"\d+",
                        soup.select_one(".cl_search_result").get_text(strip=True),
                    )[0]
                )
                shops = soup.select(".cl_shop_bloc")
                if not shops:
                    raise ValueError("Incomplete e-amusement page")
                for shop in shops:
                    key = shop["data-fdesc"]
                    if key in seen:
                        raise ValueError("Duplicate e-amusement result")
                    seen.add(key)
                    row = dict(
                        name=shop["data-name"],
                        address=shop["data-address"],
                        region=region,
                        lang="ja",
                        access=shop.get("data-access"),
                        openingHours=shop.get("data-operationtime"),
                        coordinates=point(
                            shop.get("data-latitude"), shop.get("data-longitude")
                        ),
                        link=BASE + "detail.html?fdesc=" + key,
                    )
                    combine(rows, key, row, *definition)
                if len(seen) == total:
                    break
                if len(seen) > total or page >= 100:
                    raise ValueError("Unexpected page count")
                page += 1
    return rows
