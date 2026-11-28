<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Contributing to NAVIC — Open-Source Virtual Master Tailor

Welcome! NAVIC is a free, open-source tailoring education and garment-construction platform built by and for master tailors, home stitchers, pattern makers, educators, translators, and software engineers.

---

## 1. Contributor Licensing & Developer Certificate of Origin (DCO 1.1)

NAVIC uses the **Developer Certificate of Origin (DCO) 1.1** rather than a proprietary CLA so contributors retain copyright over their work while licensing it openly under NAVIC's component licenses.

Every commit submitted in a Pull Request must include a `Signed-off-by` trailer certifying compliance with the official [Developer Certificate of Origin 1.1](https://developercertificate.org/) — confirming that you created the contribution yourself (or have the right to submit it under the applicable open-source license in this repository) and understand that the record of your contribution is public and redistributed indefinitely under that license.

Sign off commits automatically with Git's `-s` flag:

```bash
git commit -s -m "feat: add concise description of change"
```

This appends:

```text
Signed-off-by: Your Name <your.email@example.com>
```

Pull requests missing DCO sign-off trailers will fail the automated `governance-and-licenses` GitHub Actions check.

---

## 2. Exact License Scope for Contributions

Every new source or documentation file must include an `SPDX-License-Identifier` header matching its directory scope (full verbatim texts live in `LICENSES/`):

| Directory / File Scope | Status | License (`SPDX-License-Identifier`) |
|---|---|---|
| `apps/**`, `services/**`, `infra/**`, `scripts/**`, `.github/**` | Phase 2 in PR #1; CI in PR #2 | `AGPL-3.0-or-later` |
| `packages/pattern-engine/**`, `packages/fabric-engine/**`, `packages/pdf-engine/**` | Planned (Phases 3–9) | `LGPL-3.0-or-later` *(standalone original libraries; must NOT embed GPL-3.0-only / AGPL-3.0-only code without explicit license upgrade review)* |
| `docs/**`, `README.md`, `CONTENT_LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`, `packages/knowledge-base/**`, `community/tutorials/**`, `community/validations/**` | `docs/` live; `packages/knowledge-base/` & `community/` planned (Phases 6–10) | `CC-BY-SA-4.0` *(kept strictly separate from AGPL/LGPL source code files)* |

Do not introduce `GPL-2.0-only`, proprietary, or non-OSI source-available dependencies (`SSPL`, `BSL`, `Elastic License v2`, `Commons Clause`), or mandatory paid cloud APIs for core tailoring features.

---

## 3. Ways to Contribute (Current & Planned Tracks)

### Available Today (Current Repository & Phase 2 Review)
- **Documentation & Tailoring Method References (`docs/`):** Documented drafting references, measurement definitions, tape-placement guidance, and accessibility feedback.
- **Core Backend & Frontend Engineering:** Bug fixes, tests, PostgreSQL migration hygiene, accessibility improvements, and CI hardening once Phase 2 (PR #1) is merged.

### Planned Community Tracks (Phases 3–10)
- **Garment Templates & Drafting Formulas (Phase 3+):** Versioned drafting modules citing a documented method, separating body measurements, garment lengths, wearing ease, and design ease, with multi-body-shape geometry & seam-matching tests (`<= 2 mm`).
- **Physical Toile / Muslin Pattern Validation (Phase 3+ / Phase 10):** Structured fit reports using anonymized test measurements, fabric specs, and tailor sign-off required to promote a pattern from `math_verified` to `toile_verified`.
- **NAVIC Beginner Tutorials, Technical SVG Diagrams & Translations (Phases 6–7):** Beginner-friendly lessons, original SVG illustrations, and locale packs (`en`, `hi`, `hinglish`, plus regional Indian and global languages) under `CC-BY-SA-4.0`.

---

## 4. Pull Request, Privacy & Safety Rules

- Always branch off `main` (`feat/...`, `fix/...`, `docs/...`) and open a Pull Request. Never push directly to `main`.
- **Never commit real customer names, real identifiable body measurements, real phone numbers, personal emails, API keys, private keys, or `.env` files.**
- Use RFC 2606 example domains (`@example.com`) and clearly fictional placeholder names/numbers in tests.
- All automated GitHub Actions checks (Gitleaks secret scan, license/DCO verification, backend PostgreSQL tests, and frontend build/tests) must pass before review.
