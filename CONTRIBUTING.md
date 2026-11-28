# Contributing to NAVIC — Open-Source Virtual Master Tailor

Welcome! NAVIC is a free, open-source tailoring education and garment-construction platform built by and for master tailors, home stitchers, pattern makers, educators, translators, and software engineers.

Every contribution—whether it is a verified Indian or Western garment drafting formula, a physical muslin/toile fit test, a beginner tutorial diagram, a Hindi/regional translation, or a code improvement—helps make accurate tailoring accessible to everyone worldwide.

---

## Licensing of Contributions

By submitting a Pull Request to NAVIC, you agree that your contributions are licensed under the project's open-source licenses:
- **Main Web Application (`apps/web`, `services/api`):** GNU AGPL-3.0-or-later ([`LICENSE`](LICENSE))
- **Standalone Core Libraries (`packages/pattern-engine`, `packages/fabric-engine`, `packages/pdf-engine`):** GNU LGPL-3.0-or-later *(or GPLv3+/AGPL-3.0 where incorporating compatible upstream copyleft code)*
- **Educational Content, Drafting Docs, SVG Illustrations, Toile Reviews & Translations (`docs/`, `packages/knowledge-base/`, `community/`):** CC BY-SA 4.0 ([`CONTENT_LICENSE`](CONTENT_LICENSE))

No proprietary, closed-source, or paid-only dependencies may be introduced without free open-source alternatives.

---

## Ways You Can Contribute

### 1. Garment Templates & Drafting Formulas (Phase 3+)
- Each garment block must cite a **documented drafting method** (e.g., ITI Dress Making, Shakuntala/USHA/classic Indian master-tailor systems, Winifred Aldrich, etc.).
- Separate **body measurements**, **garment lengths/depths**, **wearing ease**, and **design ease**—never bake ease into raw body measurements.
- Include unit tests across multiple body shapes (petite, standard, plus-size, tall) verifying seam-length matching (`<= 2 mm`), sleeve-to-armhole ease bounds, and valid non-self-intersecting cutting outlines.

### 2. Physical Toile / Muslin Pattern Validation
- NAVIC never claims a digital pattern is production-ready without real fabric testing.
- Tailors can submit structured **Toile Validation Reports** listing:
  - Pattern template & `formula_version` tested
  - Anonymized test body measurements (never include real customer names, phone numbers, or personal PII!)
  - Fabric type & width used
  - Seam alignment, armhole comfort, neckline sit, and drape observations
  - Recommended adjustments (if any)
- Verified physical tests promote a pattern from `math_verified` to `toile_verified` with public credit to the reviewing tailor.

### 3. NAVIC Beginner Tutorials & Technical SVG Diagrams
- Write lessons assuming the learner has **never touched a sewing machine**.
- Explain every tailoring term in plain language (e.g., *armhole / muddha*, *wearing ease / comfort loosing*, *grainline / seedha dhaga*).
- Use clean, original technical SVG diagrams—never copyrighted stock photos or decorative filler images.

### 4. Translations & Local Tailoring Glossaries
- Help translate UI strings, tape-placement guides, and beginner lessons into Hindi, Hinglish, Punjabi, Tamil, Telugu, Marathi, Bengali, Gujarati, Urdu, and global languages.

### 5. Software Engineering & Bug Fixes
- Branch off `main` using a descriptive feature branch (`feat/...`, `fix/...`, `docs/...`).
- Keep PRs focused and testable. Never push directly to `main`.
- Ensure all automated tests, linters, typechecks, and license checks pass before requesting review.

---

## Privacy & Safety Rules for All Contributors

- **Never commit real customer names, body measurements of real identifiable people, phone numbers, emails, API keys, or `.env` files.**
- All test fixtures must use clearly fictional names and RFC 2606 example domains (`@example.com`).
- Any feature touching customer records, measurements, patterns, or PDF exports must preserve strict per-account (`owner_user_id`) isolation and include automated isolation tests.
