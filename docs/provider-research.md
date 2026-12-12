# Provider coverage and research

Snapshot: 2026-12-12. A locator is a lead, not proof of complete coverage.
Before adding an adapter, check terms, stable store identifiers, pagination,
territories, refresh cadence and how an empty result differs from an outage.

| Provider | Evidence and next step |
| --- | --- |
| [e-amusement](https://p.eagate.573.jp/game/facility/search/p/list.html?finder=area&gkey=IIDX&pref=JP-13&page=1) | Live JP import: 751 unique provider IDs across 47 prefecture queries per game/model. 686 IDs matched unambiguous v1 entries. All 751 had coordinates. A game listing and a model listing describe availability, not additive machine counts. |
| [ALL.Net](https://location.am-all.net/alm/top?lang=en) | Direct connections timed out during migration. Adapter based on v1 selectors and synthetic markup tests only. Verify the selectors, current game codes, country coverage and empty pages on a reachable runner before accepting its first PR. |
| [Bandai Namco](https://taiko.namco-ch.net/taiko/en/) | The [Taiko tournament store list](https://taiko.namco-ch.net/taiko/en/wcs2024/location/general_store.php) is event-specific. Verify a continuously updated locator for each region before importing. |
| [Taito](https://musicdiver.jp/store.html) | MUSIC DIVER links to a store search, but [Taito announced the end of Japanese network service](https://musicdiver.jp/news.html) for November 30, 2026. Confirm what ongoing listings represent; prefer curated records for offline machines. |
| [Andamiro](https://andamiro.com/global/sub1/1_1_v.php?no=1) | The product page and a [historical Japanese listing announcement](https://xx.piugame.com/bbs/board.php?bo_table=jp_notice&page=2&sod=desc&sop=and&sst=wr_good&wr_id=6) do not establish a current global Pump It Up feed. Look for a maintained directory with stable venue IDs. |

New modules should return a complete batch keyed by source store ID for one
country, including a display name, language and cabinets. Raise on uncertain
pagination or malformed pages; never represent transport failure as closure.
