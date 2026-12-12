# Data pipeline

The Python project will support the same operations locally and in GitHub
Actions. Collection needs network access. Validation and export should be
reproducible from a checkout without contacting upstream services.

## Inputs and outputs

| Planned path | Ownership |
| --- | --- |
| `data/locations/JP.json` | Collector output for Japan, tracked in Git |
| `data/overrides/JP.json` | Human corrections for Japan, tracked in Git |
| `data/games.json` | Reviewed game metadata, tracked in Git |
| `schemas/` | JSON Schema definitions for inputs and published files |
| `_site/data/v1/` | Generated public files, excluded from Git |

Use one file per country code for locations and overrides. Keep the published
catalog global so a search can cross borders.

## Processing order

1. Fetch upstream records, starting with ALL.Net. Fail the update if collection
   is incomplete; a failed request must not erase a country's locations.
2. Normalize names, coordinates and cabinet records. Preserve alternate names
   and source identifiers. Sort consistently to keep Git diffs reviewable.
3. Validate normalized records against their schemas. Check unique IDs, game
   references and coordinate ranges before updating tracked data.
4. Apply overrides by stable location ID to a copy of the normalized records.
   Report unknown targets or conflicting edits before publication.
5. Validate the merged catalog, export compact JSON and compute checksums over
   the final bytes. Build the manifest last. See [deployment](deployment.md).

For example, to correct a misplaced arcade pin, store the corrected coordinates
in the country's override file. A later collection can change that arcade's
cabinet list without undoing the pin correction.

## Contract decisions for the next milestone

Define location and game IDs that survive renames and coordinate corrections.
Specify how to represent missing coordinates, optional cabinet counts and
alternate names. Decide how overrides distinguish an omitted field from a
field that should be cleared. Capture each decision in a schema and a small
example before importing v1 data.
