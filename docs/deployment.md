# Deployment

GitHub Actions will assemble one GitHub Pages site from the Vite build and
the [Python export](data-pipeline.md). The iOS app reads the public data
directly. Pages does not distribute the iOS binary.

## Collection automation

[Update data](../.github/workflows/update-data.yml) runs daily at 07:00 JST
(22:00 UTC) on the default branch. Manual dispatch accepts provider and country.
GitHub Actions needs permission to create pull requests. Enable squash merging
for routine updates. Branch protection still applies. A pending catalog PR
pauses new proposals. Close or merge it before resuming automation.

The job validates and exports before automatic merging. New coverage, large
drops, failed scopes, removals and possible matches require manual review.
Invalid proposals are for repair only; revalidate them before merging.
[Catalog CI](../.github/workflows/pipeline.yml) validates contributor PRs;
bot changes also run checks directly in the update job.

## Workflow map (web, iOS and Pages planned)

| Workflow | When | Responsibility |
| --- | --- | --- |
| `web.yml` | Web or contract changes | Check types, lint, test and build |
| `ios.yml` | iOS or contract changes | Build and test on a standard macOS runner |
| `pipeline.yml` | Pipeline, data or contract changes | Test, validate and dry-run export |
| `update-data.yml` | Scheduled or manual | Open a data PR when collection changes |
| `deploy.yml` | Release changes or explicit invocation | Build and publish the complete site |

Before enabling automation, choose the production branch and Pages base URL.
Scheduled workflows run from the default branch. Keep v3 previews separate
from production while the rewrite is in progress.

Open a pull request for every changed collection. Auto-merge only routine
updates after required validation passes. Potential duplicates, suspicious
removals and conflicting overrides block automatic merging and require human
review. Preserve the curated ID for confirmed duplicates. Publish only from
the merged revision. Explicitly arrange checks and deployment for bot changes;
do not depend on a workflow token triggering another workflow by push.

## Site layout

Paths are relative to the Pages site base, which may include the repository name.

```text
_site/
  index.html
  assets/
  data/v1/
    manifest.json
    locations.json
    games.json
```

Build both parts from the same revision. Validate the export and verify the
web entry point and manifest references before publishing. A data-only release
must still include the web build. A failed build leaves the previous site live.

## Client compatibility

The public format starts at `data/v1/`; its version is independent of the
repository branch. The manifest will identify the schema version, update time,
file paths and SHA-256 checksums. Clients download changed files, verify them
and activate the new catalog only when the entire set is valid.

For a breaking change, publish a new version alongside the old one while
supported iOS releases still depend on it. Test an older client against the
published files before removing compatibility.
