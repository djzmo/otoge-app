# Python catalog pipeline

Run from `pipeline/` with Python 3.10+ and a Git checkout containing the v1
baseline. No keys or root-level installation are required.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
export PYTHONPATH=src
.venv/bin/python -m unittest discover -s tests
.venv/bin/python -m otoge.cli validate
.venv/bin/python -m otoge.cli export
```

Validation and export run offline. Export builds `../_site/data/v1/` with
content-hashed JSON and rejects empty catalogs. For a private local preview
including the status pages, run `.venv/bin/python -m otoge.publish --preview`
with the same PYTHONPATH and open `dist/preview/index.html`. This preview
can display partial coverage. The live build is separate and gated. To collect from official sites, run
**one** of the following on a clean working tree:

```sh
.venv/bin/python -m otoge.cli collect
.venv/bin/python -m otoge.cli collect --provider eamusement --country JP
.venv/bin/python -m otoge.cli collect --provider allnet
```

Collection takes several minutes. If the pinned v1 commit is missing from a
shallow checkout, fetch the original main history first (`git fetch origin main`).
Collection stages data locally and writes validated proposals to `data/collected`
and `data/state`. Inspect the diff and any `dist/review.md` before committing.
After editing identities or match decisions, run
`.venv/bin/python -m otoge.cli rebuild` to regenerate country files without
fetching or advancing absence clocks. Re-run validation and export after
resolving conflicts. No command pushes to GitHub.

See [data lifecycle](../docs/data-pipeline.md), [model checks](../schemas/README.md)
and [automation](../docs/deployment.md).
