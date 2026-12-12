# Contributing to otoge.app v3

Start from `v3`. Check your branch with `git status -sb`; older branches have
a different layout. There is no repository-wide install or build step.

## Current milestone

The next deliverable is the [data contract](docs/data-pipeline.md). Start with
small examples of locations, cabinets, games, corrections and a release manifest.
Include a multilingual store and a store without coordinates. Agree on stable
identifiers and required fields before migrating the full dataset.

## Making a change

1. Keep dependencies, lockfiles, commands and tests in the project that uses them.
   Add setup instructions to that project's README when it becomes runnable.
2. For a data correction, use a manual override with the location ID and explain
   how you verified it. For a recurring extraction error, fix the collector.
3. For a format change, update the schema and examples together. Check the impact
   on installed iOS versions and previously cached data.
4. In the pull request, describe the user-visible result, checks run and any
   checks you could not run. Include screenshots for UI changes.

## Verification

For documentation, follow the relative links and run `git diff --check` for
unstaged changes or `git diff --cached --check` for staged changes. Git diff
does not include untracked files. Review new files separately.

Once projects exist, use their documented checks. Search changes should run
the same example queries on both platforms. Data changes should pass schema
validation and produce a reviewed export diff. Keep generated files, credentials
and local editor settings out of commits.
