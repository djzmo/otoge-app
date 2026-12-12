from collections import Counter
from hashlib import sha256
from html import escape


def render(bundle, manifest, providers, prefix):
    locations = bundle["locations"]
    countries = Counter(row["country"] for row in locations)
    games = Counter(
        game for row in locations for game in {c["game"] for c in row["cabinets"]}
    )
    files = manifest["files"]
    release = sha256(
        (files["locations"]["sha256"] + files["games"]["sha256"]).encode()
    ).hexdigest()[:12]

    def table(title, pairs):
        rows = "".join(
            f'<tr><th scope="row">{escape(name)}</th><td>{count:,}</td></tr>'
            for name, count in sorted(pairs, key=lambda pair: (-pair[1], pair[0]))
        )
        return f"<section><h2>{title}</h2><table><thead><tr><th>Name</th><th>Locations</th></tr></thead><tbody>{rows}</tbody></table></section>"

    coverage = "".join(
        f"<li><b>{escape(provider)}</b> · {'Verified' if verified else 'Awaiting verification'} · {escape(', '.join(codes) or 'No coverage')}</li>"
        for provider, (codes, verified) in providers.items()
    )
    downloads = "".join(
        f'<p><a href="{prefix}{entry["path"]}">{name.title()} JSON ↓</a><code>SHA-256 {entry["sha256"]}</code></p>'
        for name, entry in files.items()
    )
    labels = [(item["name"], games[item["id"]]) for item in bundle["games"]]
    updated = manifest["updatedAt"].replace("T", " ").split(".")[0]
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Arcade catalog · otoge.app</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f6f6f0;color:#122924;font:16px/1.55 system-ui,sans-serif}}
main{{max-width:980px;margin:auto;padding:36px 5% 72px}}
header,.stats,.grid{{display:flex;flex-wrap:wrap;gap:28px;justify-content:space-between}}
header{{border-bottom:2px solid;padding-bottom:16px}}strong{{font-size:22px;letter-spacing:-1px}}
h1{{font-size:clamp(38px,7vw,74px);line-height:1.05;letter-spacing:-.055em;margin:52px 0 14px}}
h2{{font-size:21px;margin:32px 0 12px}}p{{margin:10px 0 20px}}
.stats{{background:#103932;color:white;padding:24px 28px;margin:28px 0;gap:15px}}
.stats b{{display:block;color:#d1fa81;font:600 36px system-ui}}
section{{flex:1 1 290px;min-width:0}}table{{width:100%;border-collapse:collapse}}
td,th{{text-align:left;padding:9px 0;border-bottom:1px solid #c9d2cc;font-weight:400}}
td,th:last-child{{text-align:right;font-variant-numeric:tabular-nums}}thead{{color:#496259;font-size:14px}}
a{{color:#076449;font-weight:650;text-underline-offset:4px}}code{{display:block;overflow-wrap:anywhere;margin-top:6px}}
ul{{padding-left:20px}}li{{margin:7px 0}}
</style></head>
<body><main><header><strong>otoge.app</strong><a href="{prefix}manifest.json">Manifest ↗</a></header>
<h1>Arcade catalog</h1>
<p>Updated {escape(updated)} UTC · Release {release}</p>
<div class="stats"><div><b>{len(locations):,}</b>Locations</div>
<div><b>{len(countries)}</b>Countries</div><div><b>{len(labels)}</b>Supported games</div></div>
<h2>Provider coverage</h2><ul>{coverage}</ul>
<div class="grid">{table("By game", labels)}{table("By country", countries.items())}</div>
<h2>Downloads</h2>{downloads}
<a href="{prefix}releases.json">Retained releases ↗</a>
</main></body></html>
"""
