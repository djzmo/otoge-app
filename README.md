# otoge.app

Find nearby arcades that have the rhythm games you want to play. Search by
store name or address, or start from your location and filter by game.

**v3 status:** The [catalog contract](schemas/README.md), hand-written models
and [Python pipeline](pipeline/README.md) include a first e-amusement Japan
snapshot. ALL.Net coverage still needs live verification. The [Pages workflow](docs/deployment.md) blocks the first release until
both providers are verified. The app interfaces are planned.
The original web app on `main` is the reference for search behavior.

## Repository map

| Path | Purpose |
| --- | --- |
| `web/` | React, TypeScript and Vite web app |
| `ios/` | Native SwiftUI and UIKit app |
| `pipeline/` | Python tools to collect, validate and export arcade data |
| `data/` | [Collected and curated locations, overrides and games](data/README.md) |
| `schemas/` | JSON Schema contracts for source and published data |
| `.github/workflows/` | Project checks, scheduled data updates and Pages deployment |

Each project owns its dependencies and build commands. The clients share a
data format and search behavior. Neither requires a running API server.

## Where to start

- [Architecture](docs/architecture.md) explains how both apps find arcades offline.
- [Data pipeline](docs/data-pipeline.md) follows a location from collection to publication.
- [Deployment](docs/deployment.md) describes how GitHub Pages will serve the web app and data.
- [Contributing](CONTRIBUTING.md) covers changes, verification and the next milestone.

Source code is licensed under the [ISC license](LICENSE).
