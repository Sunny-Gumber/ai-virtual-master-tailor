#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Verify licenses of installed Python and npm dependencies against NAVIC's AGPL-3.0 policy.

Prohibits GPL-2.0-only, proprietary SDKs, and non-OSI source-available licenses (SSPL, BSL, etc.).
"""

import importlib.metadata as metadata
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROHIBITED_MARKERS = (
    "GPL-2.0-ONLY",
    "GPLV2 ONLY",
    "SSPL",
    "BSL-1",
    "BUSL",
    "ELASTIC-2",
    "COMMONS CLAUSE",
    "PROPRIETARY",
    "COMMERCIAL",
)


def is_prohibited(lic: str) -> bool:
    upper = lic.upper()
    return any(marker in upper for marker in PROHIBITED_MARKERS)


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
            lic = ", ".join(classifiers) if classifiers else (lic[:70] if lic else "See metadata")
        rows.append((name, version, lic.strip()))
    return rows


def check_npm_lockfile() -> list[tuple[str, str, str]]:
    lock_path = ROOT / "apps/web/package-lock.json"
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    rows: list[tuple[str, str, str]] = []
    for pkg_path, meta in sorted(lock.get("packages", {}).items()):
        if not pkg_path:
            continue
        rows.append((pkg_path, str(meta.get("version", "?")), str(meta.get("license", "MISSING"))))
    return rows


def main() -> int:
    py_rows = check_python_packages()
    npm_rows = check_npm_lockfile()
    violations: list[str] = []

    print(f"=== Python Dependencies ({len(py_rows)} installed packages) ===")
    for name, ver, lic in py_rows:
        if is_prohibited(lic):
            violations.append(f"Python {name}=={ver}: {lic}")

    print(f"=== npm Lockfile Dependencies ({len(npm_rows)} direct + transitive packages) ===")
    for path, ver, lic in npm_rows:
        if is_prohibited(lic):
            violations.append(f"npm {path}@{ver}: {lic}")

    if violations:
        print("\nLICENSE VIOLATIONS FOUND:")
        for v in violations:
            print(f"  - {v}")
        return 1

    print(
        f"OK: Verified {len(py_rows)} Python packages and {len(npm_rows)} locked npm packages "
        "against AGPL-3.0 compatibility policy. Zero violations."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
