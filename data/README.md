# Source catalog

This directory holds reviewed inputs, not deployment artifacts. The initial
2026-12-12 migration covers e-amusement Japan only. Use [examples](../schemas/README.md)
for development and [validate](../pipeline/README.md) before submitting changes.

| Path | What belongs here |
| --- | --- |
| `coverage.json` | Reviewed initial provider scopes required for publication |
| `games.json` | Games and their cabinet models |
| `collected/JP.json` | Automatically refreshed Japanese stores with source IDs |
| `curated/JP.json` | Independently maintained Japanese stores |
| `overrides/JP.json` | Corrections targeting collected Japanese store IDs |

The [pipeline](../docs/data-pipeline.md) also uses `state/` for identities,
source snapshots, match decisions and geocoding cache. Never publish this
directory. The optional local address index is `geocoding.json`.

Replace JP with the country code. Each country file is a JSON array. Create country
files when records exist. Never copy fictional fixtures into production data.

If a provider starts listing a curated arcade, flag the match for review.
After confirmation, keep the curated ID on the collected record, transfer
remaining corrections to overrides and remove the duplicate curated entry
in the same pull request.
