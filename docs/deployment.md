# Publishing the arcade catalog

GitHub Pages uses a custom Actions deployment. Development base:
`https://djzmo.github.io/otoge-app/`. The first site stays offline until
both initial providers have verified coverage. No production DNS change is needed.

## Operator steps

1. In Actions, run **Update arcade data** with provider `allnet` and country
   blank. The manual-only launchers on `main` forward to the implementations
   on `v3`. After registration, direct dispatch also works:
   `gh workflow run update-data.yml --ref v3 -f provider=allnet`.
2. Inspect the first full collection PR. Check the provider country list,
   store matches, removals and examples against the official locator.
   Resolve conflicts and rerun the [pipeline checks](../pipeline/README.md).
   Merge only after verification. GitHub Actions must be allowed to create PRs.
3. Relevant pushes to `v3` run [Publish arcade catalog](../.github/workflows/deploy.yml).
   For a manual retry use `gh workflow run deploy.yml --ref v3`. The job summary
   tells you if coverage is missing. Manual deployment cannot override this gate.
4. Check `/otoge-app/data/` for counts, coverage, timestamps and download links.
   Clients start at `data/v1/manifest.json` relative to the site base.

The [collection workflow](../.github/workflows/update-data.yml) is manual while
`main` is the default. When `v3` becomes default it runs at 07:00 JST daily.
A pending catalog PR pauses new proposals. Routine validated bot merges
explicitly dispatch publishing for public changes; state-only updates do not.
Documentation, iOS and internal state changes alone do not deploy.

## Coverage gate

`data/coverage.json` records the first complete set of countries for each
provider. The 2026-12-12 e-amusement run covered Japan. Unfiltered collection
with no failures can add a missing provider; that change requires review.
A single-country run cannot unlock a provider. The publisher also checks
all recorded scopes still have actual collected records. Failure preserves
previously collected data. Never add a marker to bypass provider review.

## Release storage

The workflow reads only `data/v1/` from the prior `gh-pages` tree. A fresh
build contains the status page at both the root and `data/` until a web
package is available. Thereafter the Vite build owns the root and must leave
`data/` reserved. Set repository variables `SITE_BASE_PATH` to `/` and
`DATA_BASE_URL` to `https://otoge.app/data/v1/` when switching domains.

The first successful build creates an orphan `gh-pages` branch. Later builds
append to that independent history. The branch tip and Pages artifact contain
only the three most recent distinct catalog versions, indexed newest-first by
`data/v1/releases.json`. Content-identical files share a URL. A web-only
redeploy preserves the current manifest timestamp. Older Git commits are
not live releases. A failed deploy can be retried against the saved tree.

The live artifact is deployed using the `github-pages` environment with
`v3` permitted. Publishing from a branch push alone is not required.
The deployment job and branch writer share a concurrency group. Use
[local preview](../pipeline/README.md) to inspect changes before publishing.
