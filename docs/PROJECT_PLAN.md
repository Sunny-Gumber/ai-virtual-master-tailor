<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Phased Project Plan — NAVIC (Open-Source Virtual Master Tailor)

Each phase delivers a **working, end-to-end tested vertical slice**—never empty UI placeholders. Core tailoring software features are designed to run **free, deterministically offline, and without mandatory paid AI APIs**, while preserving strict per-user customer privacy and honest hosting/operating cost expectations.

---

## Phase 1: Research, Repository & Technical Architecture *(Completed on `main`)*
- [x] Inspect real open-source tailoring & nesting repositories (`Seamly2D`, `OpenSloper`, `FreeSewing`, `GarmentCode`, `OpenPattern`, `Patro`, `Nestbolt`).
- [x] Establish initial architecture, database design, risk register, and license inventory.

## Phase 2: Platform Foundation, Auth/RBAC & Measurement Management Studio *(In Review — PR #1, Not Yet Merged)*
- [x] Monorepo scaffold (`apps/web`, `services/api`, `infra/docker/docker-compose.dev.yml`, `scripts/verify_licenses.py`).
- [x] Extensible PostgreSQL 16 schema + Alembic migration (`0001_phase2_core_schema.py`) separating **Body Measurements**, **Garment Lengths & Depths**, **Wearing Ease**, **Design Ease**, and **Custom Fields**.
- [x] Argon2id + JWT auth, RBAC, strict customer-level & account-level isolation, and append-only audit logs.
- [x] Mobile-first Customer & Measurement Studio with live `in` ↔ `cm` switching, interactive Front/Back/Side SVG tape-placement diagrams, non-destructive validation warnings, immutable measurement history diffs, reusable custom fields, and Seamly2D `.vit` XML import/export.
- [x] Verified locally against PostgreSQL 16 (`12/12` pytest tests, `ruff`, `3/3` Vitest tests, `tsc --noEmit`, `next build`, and desktop/mobile E2E screenshots). *(GitHub Actions backend/frontend CI will execute on Phase 2 code once PR #1 & PR #2 are merged/rebased together.)*

## Open-Source Strategy, Licensing & CI Alignment *(In Review — PR #2, Separate from PR #1)*
- [x] Full-history Gitleaks secret audit across all Git refs (`main`, `feat/phase-2-measurement-studio`, `docs/navic-open-source-strategy`).
- [x] Add verbatim SPDX texts (`LICENSE`, `LICENSES/AGPL-3.0-or-later.txt`, `LICENSES/LGPL-3.0-or-later.txt`, `LICENSES/GPL-3.0-or-later.txt`, `LICENSES/CC-BY-SA-4.0.txt`), `CONTENT_LICENSE`, DCO 1.1 `CONTRIBUTING.md`, `SECURITY.md`, and aligned documentation.
- [x] Add GitHub Actions CI (`.github/workflows/ci.yml`) for Gitleaks secret scanning, DCO & license verification, PostgreSQL 16 migrations + backend pytest/ruff, and frontend typecheck/Vitest/Next.js production build.
- [ ] Review and merge PR #1 and PR #2; add a committed Python lockfile (`requirements.lock` / `uv.lock`) and production `JWT_SECRET_KEY` startup guard before beginning Phase 3.

---

## Phase 3: Garment-Specific Parametric Pattern Drafting Engine & Customization Studio *(Planned — Not Started)*
- **Scope:** Standalone `packages/pattern-engine` (`LGPL-3.0-or-later`) with documented formulas, Shapely seam-allowance offsetting, SVG output, `PatternQCValidator`, and Design Customization Studio UI.
- **Batch 3A (Priority 1 — Indian Women's Garments):** Straight-Cut Kurti, A-Line Kurti, Punjabi Suit (Kameez + Simple Salwar), Patiala Salwar, Churidar, Palazzo, Cigarette Pants, Classic 4-Dart Saree Blouse, Princess-Cut Blouse, Anarkali Suit, Pakistani Suit, Ladies' Shirt, Basic Blouse, Lehenga, Skirt, Dupatta.
- **Batch 3B (Priority 2 & 3 — Western & Children's Garments):** Women's shirt, trousers, jeans, dress, skirt, top, jacket; Men's shirt & trousers; Baby frock, children's dress, shirt, pants, school uniform.
- **Test Gate:** Multi-body-shape CI test matrix (seam-length delta `<= 2 mm`, sleeve-to-armhole ease bounds, Shapely polygon validity, zero external network calls).

## Phase 4: Deterministic Geometry-Driven Fabric Calculator *(Planned — Not Started)*
- **Scope:** `packages/fabric-engine` (`LGPL-3.0-or-later`) computing Main, Lining, Contrast, Extra allowance, Total metres, Wastage %, and itemized Assumptions from actual generated piece polygons across `36"`, `44"`, `54"`, `58"`, `60"` + custom widths.
- **Test Gate:** Offline unit tests across all standard widths, napped vs. non-napped fabrics, multi-garment scaling, and wide-piece edge cases.

## Phase 5: Grainline-Safe Automatic Fabric Cutting Layout Studio *(Planned — Not Started)*
- **Scope:** Deterministic fold-line, grainline, and nap-safe marker placer (Shapely collision + interactive drag/lock/permitted-only rotation) + optional `Nestbolt` (`MIT`) adapter.
- **Test Gate:** Geometry tests proving zero overlap, zero out-of-bounds placement, and strict `cut_on_fold` / `nap_locked` enforcement.

## Phase 6: Open Visual Stitching Instructions & Tutorial Library *(Planned — Not Started)*
- **Scope:** Community-contributable `CC-BY-SA-4.0` cutting sequences, joining order, seam locations, finishing steps, original technical SVG diagrams, and multilingual locale packs (`en`, `hi`, `hinglish`, expandable).
- **Test Gate:** Schema validation linking every step to valid pattern piece IDs and valid SVG assets.

## Phase 7: NAVIC Beginner Learning Mode *(Planned — Not Started)*
- **Scope:** 4-tier skill selector driving plain-language tailoring tooltips across the UI + 14-module complete beginner curriculum (`CC-BY-SA-4.0`) with SVG diagrams, time estimates, common mistakes, quality checkpoints, and learner progress tracking.
- **Test Gate:** End-to-end learner flow and glossary coverage tests.

## Phase 8: Optional AI Virtual Master Tailor + Deterministic Offline Assistant *(Planned — Not Started)*
- **Scope:** Baseline zero-cost **Deterministic Offline Knowledge-Base & Rule Assistant** + optional configurable LLM adapter supporting local open-weight models (Ollama / llama.cpp / vLLM on local hardware) or user-supplied external providers (billed by provider). Strict read-only tool-calling to verified calculation engines.
- **Test Gate:** Offline tests (network disabled), local Ollama adapter tests, and adversarial safety tests verifying refusal to fabricate measurements in EN/HI/Hinglish.

## Phase 9: 1:1 True-Scale PDF & Tiled Export Centre *(Planned — Not Started)*
- **Scope:** `packages/pdf-engine` (`LGPL-3.0-or-later`) generating all 7 PDFs (`A4`, `A3`, `A0`) via ReportLab with `5 cm × 5 cm` and `2 in × 2 in` calibration squares, alignment crosshairs, and authenticated ownership-checked downloads.
- **Test Gate:** Automated PDF coordinate scale verification (`5 cm == 141.732 pt ± 0.05 pt`) and tile boundary continuity tests.

## Phase 10: Self-Hosting Docker Package, Community Contribution System & Hardening *(Planned — Not Started)*
- **Scope:** Order Management & Studio Dashboard, documented production self-hosting Docker Compose (`postgres`, `api`, `web`, optional `--profile local-ai` Ollama), `.env.example`, backup/restore scripts, public instance rate-limiting/fair-use quotas, and Community Contribution workflows (garment template PR checklists, physical toile validation sign-off forms, translation workflow).
- **Test Gate:** Full GitHub Actions CI regression suite (unit + geometry + PDF scale + API isolation + Gitleaks + license/DCO audit + Docker self-host smoke test).
