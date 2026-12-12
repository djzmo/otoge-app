# otoge.app

Find nearby arcades that have the rhythm games you want to play. Search by
store name or address, or start from your location and filter by game.

**v3 status:** Repository foundation only. The apps, data pipeline, schemas
and deployment workflows are planned. There is nothing to install or run yet.
The original web app on `main` is the reference for search behavior.

## Repository map

| Planned path | Purpose |
| --- | --- |
| `web/` | React, TypeScript and Vite web app |
| `ios/` | Native SwiftUI and UIKit app |
| `pipeline/` | Python tools to collect, validate and export arcade data |
| `data/` | Normalized locations by country, manual corrections and game metadata |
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
