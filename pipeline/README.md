# Python catalog tools

Use Python 3.10 or later. Run from `pipeline/`:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python src/otoge/validate.py
PYTHONPATH=src .venv/bin/python -m unittest discover -s tests
```

Validation reads the repository's [source data](../data/README.md) offline.
Tests also exercise the [example catalog](../schemas/README.md) and its
checksums. The source registry starts empty; passing source validation does
not mean it is ready to publish.

[models.py](src/otoge/models.py) defines wire types for validated dictionaries.
Use [validate.py](src/otoge/validate.py) at file boundaries. Collection,
migration, applying corrections and export are future pipeline work.
