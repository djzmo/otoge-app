# Source catalog

This directory holds reviewed inputs, not deployment artifacts. The game
registry is initially empty pending migration. Use [examples](../schemas/README.md)
for development and [validate](../pipeline/README.md) before submitting changes.

| Path | What belongs here |
| --- | --- |
| `games.json` | Games and their cabinet models |
| `collected/JP.json` | Automatically refreshed Japanese stores with source IDs |
| `curated/JP.json` | Independently maintained Japanese stores |
| `overrides/JP.json` | Corrections targeting collected Japanese store IDs |

Replace JP with the country code. Each file is a JSON array. Create country
files when records exist. Never copy fictional fixtures into production data.

If a provider starts listing a curated arcade, flag the match for review.
After confirmation, keep the curated ID on the collected record, transfer
remaining corrections to overrides and remove the duplicate curated entry
in the same pull request.
