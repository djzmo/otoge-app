"""Assemble a Pages site from validated inputs and verified retained releases."""

import argparse
import hashlib
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path

from .catalog import export, records, write
from .status import render
from .validate import ROOT, read, validate

PROVIDERS = {"allnet": "ALL.Net", "eamusement": "e-amusement"}


def coverage(root):
    approved = read(root / "coverage.json")
    observed = {name: set() for name in PROVIDERS}
    for row in records(root, "collected"):
        for name in row["sources"]:
            if name in observed:
                observed[name].add(row["country"])
    missing = [
        name
        for name, countries in observed.items()
        if not approved.get(name) or not set(approved[name]).issubset(countries)
    ]
    return observed, missing


def release_key(manifest):
    return tuple(manifest["files"][key]["sha256"] for key in ("locations", "games"))


def retain(output, previous):
    current = read(output / "manifest.json")
    history = []
    if previous is not None:
        history = read(previous / "releases.json")
        if not history or history[0] != read(previous / "manifest.json"):
            raise ValueError("Inconsistent previous release index")
        for manifest in history:
            validate("manifest", manifest)
        if release_key(current) == release_key(history[0]):
            current = history[0]
    releases = [current]
    for manifest in history:
        if len(releases) == 3:
            break
        if release_key(manifest) in {release_key(item) for item in releases}:
            continue
        for name, entry in manifest["files"].items():
            filename = f"{name}.{entry['sha256'][:16]}.json"
            if entry["path"] != filename:
                raise ValueError("Filename does not match checksum")
            target = output / filename
            if not target.exists():
                shutil.copyfile(previous / filename, target)
            if hashlib.sha256(target.read_bytes()).hexdigest() != entry["sha256"]:
                raise ValueError("Corrupt retained file: " + filename)
        releases.append(manifest)
    write(output / "manifest.json", current)
    write(output / "releases.json", releases)
    return current


def build(root, site, previous=None, web=None, preview=False):
    observed, missing = coverage(root)
    if missing and not preview:
        raise ValueError("Unverified coverage: " + ", ".join(missing))
    if site.exists():
        raise ValueError("Use a fresh site directory")
    if web:
        if not (web / "index.html").is_file() or (web / "data").exists():
            raise ValueError("Web build must provide index.html and reserve /data/")
        shutil.copytree(web, site)
    output = site / "data/v1"
    export(root, output, datetime.now(timezone.utc).isoformat())
    manifest = retain(output, previous)
    bundle = {
        key: read(output / entry["path"]) for key, entry in manifest["files"].items()
    }
    providers = {
        label: (sorted(observed[name]), name not in missing)
        for name, label in PROVIDERS.items()
    }
    for target, prefix in [(site / "data", "v1/"), (site, "data/v1/")]:
        if target == site and web:
            continue
        page = render(bundle, manifest, providers, prefix)
        (target / "index.html").write_text(page, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--web", type=Path)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    root = ROOT / "data"
    _, missing = coverage(root)
    if missing and not args.preview:
        message = "Publishing blocked. Awaiting verified coverage: " + ", ".join(
            missing
        )
        print(message)
        if os.getenv("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
                print(message, file=summary)
        return
    site = ROOT / "pipeline/dist" / ("preview" if args.preview else "site")
    if site.exists():
        shutil.rmtree(site)
    build(root, site, args.previous, args.web, args.preview)
    if not args.preview and os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as outputs:
            print("ready=true", file=outputs)
    print(site)


if __name__ == "__main__":
    main()
