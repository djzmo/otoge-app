# Working on otoge.app

Read [README.md](README.md) for current status. This is a rewrite of the
arcade rhythm game locator. Check `git status -sb` first. Use `main` as a
read-only v1 reference and work on v3 or its feature branches. Local
`packages/` leftovers from v2 are not part of v3. Leave them alone.

## Find the right context

- Search, maps or offline behavior: [architecture](docs/architecture.md).
- Collection, corrections or contracts: [data pipeline](docs/data-pipeline.md).
- Publishing or caching: [deployment](docs/deployment.md).
- Milestones and checks: [contributing](CONTRIBUTING.md).

For search parity, inspect v1 without switching branches:

```sh
git show main:packages/api/src/service/StoreService.ts
git show main:packages/api/src/repository/StoreRepository.ts
```

The service defines radius fallback; the repository defines text and game
filters. Preserve the behavior without porting Redis or the API.

## Keep projects independent

- `web/`: React, TypeScript, Vite and npm. `ios/`: SwiftUI and UIKit with
  Xcode. `pipeline/`: Python. Run commands inside the affected project.
- No Lerna, workspace manager, root package manifest or shared runtime package.
  Use JSON Schema and hand-written models. No server is required for search.
- Follow the [v1 catalog contract](schemas/README.md). Change the schemas,
  fixtures and hand-written Python, Swift and TypeScript models together.
  Run the contract checks linked there. Keep provider IDs out of client JSON.
- Keep `data/collected/`, `data/curated/` and `data/overrides/` separate.
  Automated changes require PRs. Flag possible duplicates for human review;
  preserve the curated ID when merging. Never edit generated
  Pages files to correct data. Preserve stable IDs across refreshes.
- Keep both clients compatible with the published contract. Check all selected
  games before deciding whether a nearby search radius has results.

## Pipeline work

See [commands](pipeline/README.md) and [lifecycle](docs/data-pipeline.md).
Prefer offline tests and export. Live collection rewrites tracked state and
can take several minutes. Never infer closure from failed or skipped batches.
Keep the 07:00 JST schedule and 7/30 successful-day thresholds in sync with
the tests and workflows. Do not publish state, review proposals or raw HTML.

## Pages releases

See [deployment](docs/deployment.md). Keep manual dispatch inputs on main
and v3 aligned. Never use preview output as a Pages artifact. The public
manifest uses hash-qualified filenames; retain the last three distinct
catalogs, not the last three workflow runs.

## Before handing off

Read the affected project's README if present. Until a project has runnable
checks, verify the changed documentation and examples directly. For schema
changes, check both clients and the exporter, including old cached files.
Run the relevant documented checks and report anything unverified. Update
the project README when adding commands or changing setup. Keep this guide
short and update it when recurring mistakes reveal a missing rule. Put
shared instructions here; [CLAUDE.md](CLAUDE.md) imports this file.
