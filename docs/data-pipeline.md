# Data lifecycle

[Run the CLI](../pipeline/README.md) to collect or validate the
[source catalog](../data/README.md). Country files are the reviewable result.
Only the [public export](../schemas/README.md) belongs on Pages.

## Collection and reconciliation

See [provider coverage and feasibility](provider-research.md).

The ALL.Net adapter discovers games and countries from the locator. The
e-amusement adapter covers 47 Japanese prefectures and checks each result
count across pages. Requests run sequentially with throttling and bounded
retries. A failed, malformed or completely empty provider-country batch
cannot advance absence timers or replace that scope. A discovery failure
skips the provider. Other successful batches can still be proposed.

The baseline is Git commit `2f9708e9bc1e5dec830e9d26ffe1a311099a3e83`.
Only current listings create locations. A unique historical provider ID
can restore romanizations for unchanged fields. Reusing old coordinates
also requires matching normalized name and address. Never publish an old
cabinet or store solely because it appeared in v1.

Matching compares normalized names and addresses, distance, floors and
historical pairs. A strong one-to-one match can join a new record to an
existing ID. Conflicting floors, competing matches and curated candidates
go to review. Previously assigned distinct IDs never merge automatically.

## Git-tracked state

- `identities.json`: provider:country:store key to permanent location ID.
  Keep retired keys for reappearances.
- `sightings.json`: per-source records, first observation and pending
  absences. Healthy unchanged records do not generate daily timestamp diffs.
- `matches.json`: put a review pair key, exactly as reported, against the
  string `separate` to reject a match. Confirm a merge by assigning both
  provider keys the same ID and reconciling any overrides. For a curated
  match retain its ID, transfer corrections, then remove the curated copy.
  Rebuild the proposal before publishing.
- `geocoding.json` under state: cached coordinates by country and normalized
  address. For local geocoding supply exact address points in the separate
  `data/geocoding.json` array, each with country, address, lat and lng.
  Use only redistributable data. Clear affected cache entries after corrections.

Manual overrides take priority over current provider coordinates, historical
coordinates and local lookup. Unknown coordinates stay absent. The Geocoder
interface allows optional adapters later. No external geocoder is configured.

## Grace periods

First absence starts day zero. Each later successful observation date
in Japan advances the clock once. Failures, skipped dates and repeats do
not advance it. A reappearance resets the clock. Missing cabinets expire
after seven days when another remains. If all sources disappear, retain
the location until all have been missing for 30 days and require approval
of the removal PR. Do not publish an unreviewed proposal.

Export combines collected and curated locations, applies explicit operations
to collected records, strips sources and state, and validates the public
catalog. Official links are retained. A stale override stops validation.
