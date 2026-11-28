#!/usr/bin/env python3
"""Verify licenses of all installed Python and Node.js third-party dependencies.

Fails with exit code 1 if any strong copyleft (GPL / AGPL) runtime dependency is detected.
"""

import importlib.metadata as metadata
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_SUBSTRINGS = ("AGPL", "GPL-2", "GPL-3", "GPLv2", "GPLv3")
ALLOWED_LGPL = ("LGPL",)  # Dynamic library bindings such as psycopg (LGPL-3.0)


def check_python_packages() -> list[tuple[str, str, str]]:
    rows: list[tuple[str, str, str]] = []
    for dist in sorted(metadata.distributions(), key=lambda d: d.metadata["Name"].lower()):
        name = dist.metadata["Name"]
        if name == "master-tailor-api":
            continue
        version = dist.version
        lic = dist.metadata.get("License-Expression") or dist.metadata.get("License") or ""
        if not lic or lic == "UNKNOWN" or len(lic) > 80:
            classifiers = [
                c.split(" :: ")[-1]
                for c in dist.metadata.get_all("Classifier", [])
                if c.startswith("License ::")
            ]
            lic = ", ".join(classifiers) if classifiers else (lic[:70] if lic else "See package metadata")
        rows.append((name, version, lic.strip()))
    return rows


def check_npm_packages() -> list[tuple[str, str, str]]:
    pkg_json = json.loads((ROOT / "apps/web/package.json").read_text(encoding="utf-8"))
    deps = {**pkg_json.get("dependencies", {}), **pkg_json.get("devDependencies", {})}
    rows: list[tuple[str, str, str]] = []
    node_modules = ROOT / "apps/web/node_modules"
    for name in sorted(deps.keys()):
        meta_path = node_modules / name / "package.json"
        if meta_path.exists():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            lic = meta.get("license", "UNKNOWN")
            if isinstance(lic, dict):
                lic = lic.get("type", "UNKNOWN")
            rows.append((name, meta.get("version", deps[name]), str(lic)))
        else:
            rows.append((name, deps[name], "NOT_INSTALLED"))
    return rows


def is_forbidden(lic: str) -> bool:
    upper = lic.upper()
    if any(ok in upper for ok in ALLOWED_LGPL):
        return False
    return any(bad in upper for bad in FORBIDDEN_SUBSTRINGS)


def main() -> int:
    py_rows = check_python_packages()
    npm_rows = check_npm_packages()
    violations: list[str] = []

    print("=== Python Dependencies (services/api) ===")
    for name, ver, lic in py_rows:
        print(f"  {name:24s} {ver:12s} {lic}")
        if is_forbidden(lic):
            violations.append(f"Python {name}=={ver}: {lic}")

    print("\n=== Direct Node.js Dependencies (apps/web) ===")
    for name, ver, lic in npm_rows:
        print(f"  {name:24s} {ver:12s} {lic}")
        if is_forbidden(lic):
            violations.append(f"npm {name}@{ver}: {lic}")

    if violations:
        print("\nLICENSE VIOLATIONS FOUND:")
        for v in violations:
            print(f"  - {v}")
        return 1

    print(f"\nOK: Verified {len(py_rows)} Python packages and {len(npm_rows)} direct npm packages. Zero GPL/AGPL violations.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
