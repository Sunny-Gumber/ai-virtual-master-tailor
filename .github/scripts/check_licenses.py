#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""CI license and governance verifier for NAVIC.

Checks:
  1. Required root and LICENSES/ SPDX verbatim texts are present and non-empty.
  2. When apps/web/package-lock.json is present, verifies all direct and transitive
     npm dependency licenses against NAVIC's AGPL-3.0 compatibility rules.
  3. When invoked with --check-python-env, verifies all installed Python packages
     against NAVIC's AGPL-3.0 compatibility rules.
"""

import argparse
import importlib.metadata as metadata
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

REQUIRED_LICENSE_FILES = [
    "LICENSE",
    "CONTENT_LICENSE",
    "LICENSES/AGPL-3.0-or-later.txt",
    "LICENSES/LGPL-3.0-or-later.txt",
    "LICENSES/GPL-3.0-or-later.txt",
    "LICENSES/CC-BY-SA-4.0.txt",
]

# Licenses incompatible with AGPL-3.0-or-later or non-OSI / proprietary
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


def is_prohibited(license_str: str) -> bool:
    upper = license_str.upper()
    return any(marker in upper for marker in PROHIBITED_MARKERS)


def verify_license_files() -> list[str]:
    errors: list[str] = []
    for rel in REQUIRED_LICENSE_FILES:
        path = ROOT / rel
        if not path.exists() or path.stat().st_size < 200:
            errors.append(f"Missing or incomplete required license file: {rel}")
    return errors


def verify_npm_lockfile() -> list[str]:
    lock_path = ROOT / "apps/web/package-lock.json"
    if not lock_path.exists():
        print("apps/web/package-lock.json not present on this branch; skipping npm lockfile audit.")
        return []

    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    packages = lock.get("packages", {})
    errors: list[str] = []
    checked = 0
    for pkg_path, meta in packages.items():
        if not pkg_path:
            continue
        checked += 1
        lic = str(meta.get("license") or "MISSING")
        if is_prohibited(lic):
            errors.append(f"Prohibited npm license: {pkg_path} ({meta.get('version')}) -> {lic}")
    print(f"Audited {checked} npm packages from apps/web/package-lock.json.")
    return errors


def verify_python_env() -> list[str]:
    errors: list[str] = []
    checked = 0
    for dist in sorted(metadata.distributions(), key=lambda d: d.metadata["Name"].lower()):
        name = dist.metadata["Name"]
        if name == "master-tailor-api":
            continue
        checked += 1
        lic = dist.metadata.get("License-Expression") or dist.metadata.get("License") or ""
        if not lic or lic == "UNKNOWN" or len(lic) > 80:
            classifiers = [
                c.split(" :: ")[-1]
                for c in dist.metadata.get_all("Classifier", [])
                if c.startswith("License ::")
            ]
            lic = ", ".join(classifiers) if classifiers else lic[:70]
        if is_prohibited(lic):
            errors.append(f"Prohibited Python license: {name}=={dist.version} -> {lic}")
    print(f"Audited {checked} installed Python packages.")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-python-env", action="store_true")
    args = parser.parse_args()

    errors: list[str] = []
    errors.extend(verify_license_files())
    errors.extend(verify_npm_lockfile())
    if args.check_python_env:
        errors.extend(verify_python_env())

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print("OK: All required license texts and audited dependencies comply with NAVIC policy.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
