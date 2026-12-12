# Catalog contract v1

These JSON Schema Draft 2020-12 files describe one public catalog and its
source records. Schema IDs are logical identifiers resolved locally by the
[Python validator](../pipeline/README.md). No schema server is needed.

| File | Schema | Example |
| --- | --- | --- |
| Collected country | [collected](collected.schema.json) | [JP](examples/collected/JP.json) |
| Curated country | [locations](locations.schema.json) | [JP](examples/curated/JP.json) |
| Country corrections | [overrides](overrides.schema.json) | [JP](examples/overrides/JP.json) |
| Game registry | [games](games.schema.json) | [games](examples/games.json) |
| Public catalog | [locations](locations.schema.json) | [locations](examples/locations.json) |
| Release metadata | [manifest](manifest.schema.json) | [manifest](examples/manifest.json) |

Examples are synthetic. For local fixture imports, games.json and locations.json
keep their simple names. The published paths insert the first 16 lowercase
SHA-256 digits before .json. Hash the exact bytes including final newlines.
Update the manifest example paths and checksums after editing the fixtures.
Resolve paths relative to the manifest URL, verify the full SHA-256 and keep
the last valid catalog if a download fails. Refresh the manifest on a 404.

## Identity and search

- A [location](location.schema.json) requires an ID, localized name, country
  and cabinet array. Generate eight random ASCII letters or digits once,
  checking all existing IDs. Treat IDs as case-sensitive. Reuse them on refresh.
- Country is an uppercase ISO 3166-1 alpha-2 code. Region, city, address,
  directions (`access`), opening hours and coordinates are optional. Provide
  latitude and longitude together. Never substitute zero for missing values.
- [Localized values](common.schema.json) map BCP 47 tags to nonblank text.
  Use `ja-Latn` for romanized Japanese. Search all representations. The Python
  checker enforces the custom `bcp47` and `iso-country` formats.
- A [game](game.schema.json) has a stable slug, display name and nested models.
  Model IDs are unique within a game. An empty models list is allowed.
  A [cabinet](cabinet.schema.json) identifies a game, optionally its model,
  free-text version, positive unit count and localized remarks. Omit unknowns,
  including model and count. Never infer a standard model or one unit.
- Collected records require `sources`, keyed by provider slug with string
  identifiers. These appear in the public Git repository but never in client
  JSON. Publish official HTTP(S) URLs under `links` when available.

## Corrections

One [override](override.schema.json) can target each collected ID in its country.
At least one operation is required. Omission means leave the original alone.

- `set` replaces whole fields, including all languages of a localized field.
- `remove` clears optional fields. Do not also set those fields.
- `removeCabinets` matches entire records, then `addCabinets` adds new ones.
  To correct a count, remove the old entry and add its replacement.

IDs, countries and provider references cannot be edited through an override.
Stale targets, duplicate IDs and invalid game/model references require review.
The Python checks cover these relationships beyond individual schema validation.

## Model checks

Run the [pipeline checks](../pipeline/README.md) and both client checks when
changing public fields. These check data models only; no app project is needed.

From `web/`:

```sh
npx --yes --package typescript@5.7.3 tsc --noEmit --strict --resolveJsonModule --esModuleInterop --module commonjs tests/contract.ts
```

From `ios/` with the Swift compiler:

```sh
swiftc Otoge/Models/Catalog.swift Tests/ContractCheck.swift -o /tmp/otoge-contract-check
/tmp/otoge-contract-check
```
