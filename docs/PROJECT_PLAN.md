# Phased Project Plan — NAVIC (Open-Source Virtual Master Tailor)

Each phase delivers a **working, end-to-end tested vertical slice**—never empty UI placeholders. All core tailoring features must work **free, publicly, deterministically offline, and without paid API keys**, while maintaining strict per-user customer privacy.

---

## Phase 1: Research, Repository & Technical Architecture *(Completed on `main`)*
- [x] Inspect real open-source tailoring & nesting repositories (`Seamly2D`, `OpenSloper`, `FreeSewing`, `GarmentCode`, `OpenPattern`, `Patro`, `Nestbolt`).
- [x] Establish initial architecture, database design, risk register, and license inventory.

## Phase 2: Platform Foundation, Auth/RBAC & Measurement Management Studio *(In Review — PR #1)*
- [x] Monorepo foundation (`apps/web`, `services/api`, `infra/docker`, `scripts/`).
- [x] Extensible PostgreSQL 16 schema + Alembic migration (`0001_phase2_core_schema.py`) separating **Body Measurements**, **Garment Lengths & Depths**, **Wearing Ease**, **Design Ease**, and **Custom Fields**.
- [x] Argon2id + JWT auth, RBAC, strict customer-level & account-level isolation, and append-only audit logs.
- [x] Mobile-first Customer & Measurement Studio with live `in` ↔ `cm` switching, interactive Front/Back/Side SVG tape-placement diagrams, non-destructive validation warnings, immutable measurement history diffs, reusable custom fields, and Seamly2D `.vit` XML import/export.
- [x] Verified with 12/12 real PostgreSQL backend tests (including migration round-trip), 3/3 frontend Vitest tests, Ruff lint, TypeScript/Next.js build, and live desktop/mobile screenshots.

## Open-Source & Licensing Alignment *(Current — PR #2, Separate from PR #1)*
- [x] Pre-publicity security & PII audit across full Git history.
- [x] Adopt 3-tier open-source licensing (`AGPL-3.0-or-later` main app, `LGPL-3.0-or-later` standalone engines, `CC BY-SA 4.0` educational content) and update all 6 core docs + governance files (`LICENSE`, `CONTENT_LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`).
- [ ] Review & merge PR #1 and PR #2 before beginning Phase 3.

---

## Phase 3: Garment-Specific Parametric Pattern Drafting Engine & Customization Studio *(Gated on Phase 2 & Licensing Review)*
**Deliverables:**
- `packages/pattern-engine` (`LGPL-3.0-or-later`): 100% deterministic, offline-capable Python geometry kernel (`Point`, `CubicBezier`, `PatternPiece`, `StitchingSeam`, Shapely seam-allowance offsetter, SVG renderer, `PatternQCValidator`).
- **Batch 3A (Priority 1 — Indian Women's Garments):** Straight-Cut Kurti, A-Line Kurti, Punjabi Suit (Kameez + Simple Salwar), Patiala Salwar, Churidar, Palazzo, Cigarette Pants, Classic 4-Dart Saree Blouse, Princess-Cut Blouse, Anarkali Suit, Pakistani Suit, Ladies' Shirt, Basic Blouse, Lehenga, Skirt, Dupatta.
- **Batch 3B (Priority 2 & 3 — Western & Children's Garments):** Women's shirt, trousers, jeans, dress, skirt, top, jacket; Men's shirt & trousers; Baby frock, children's dress, shirt, pants, school uniform (cross-checked against documented drafting methods and open references such as FreeSewing/OpenPattern where applicable).
- Design Customization Studio & Pattern Drafting Studio UI with zoom/pan, seam vs. cut toggle, grainline/notch inspection, formula traceability drawer, QC warnings, and explicit verification badge (`community_draft` | `math_verified` | `toile_verified`).
- **Test Gate:** Multi-body-shape test matrix validating formula outputs, seam-length matching (`<= 2 mm`), sleeve-to-armhole ease bounds, Shapely polygon validity, and SVG output—zero external network calls.

## Phase 4: Deterministic Geometry-Driven Fabric Calculator
**Deliverables:**
- `packages/fabric-engine`: Pure deterministic Python fabric calculator reading actual generated `PatternPiece` cutting outlines.
- Supports widths `36"`, `44"`, `54"`, `58"`, `60"` + custom width; fabric types & shrinkage; garment count; nap/one-way print lock; print repeat & matching allowance.
- Outputs Main, Lining, Contrast, Extra allowance, Total metres, Wastage %, and explicit itemized Assumptions.
- **Test Gate:** Offline unit tests across all 5 standard widths, napped vs. non-napped fabrics, multi-garment scaling, and wide-piece edge cases.

## Phase 5: Grainline-Safe Automatic Fabric Cutting Layout Studio
**Deliverables:**
- Deterministic fold-line, grainline, and nap-safe marker placer (Shapely collision + skyline packing) + optional **Nestbolt (MIT)** irregular nesting adapter.
- Interactive Cutting Layout UI: drag/reposition, permitted-only rotation (blocking illegal off-grain/nap rotations with beginner explanations), piece locking, wastage %, and print preview.
- **Test Gate:** Geometry tests proving zero overlap, zero out-of-bounds placement, and strict `cut_on_fold` / `nap_locked` enforcement.

## Phase 6: Open Visual Stitching Instructions & Tutorial Library (`CC BY-SA 4.0`)
**Deliverables:**
- Structured, community-contributable cutting sequences, joining order, seam locations, finishing steps, and original technical SVG diagrams linked to real pattern piece IDs.
- Multilingual JSON/Markdown content packs (`en`, `hi`, `hinglish`, extensible to regional languages).
- **Test Gate:** Schema validation ensuring every garment has sequenced steps linked to valid pattern piece IDs and valid SVG assets.

## Phase 7: NAVIC Beginner Learning Mode (`CC BY-SA 4.0`)
**Deliverables:**
- 4-tier skill selector (`complete_beginner`, `basic_cutting`, `basic_stitching`, `experienced_tailor`) driving plain-language tailoring glossary tooltips across the entire app.
- 14-module complete beginner curriculum (tools, measuring, fabric ID, folding, marking, safe cutting, sewing machine operation, needle/thread, straight seams, sleeves, necklines, hems, final inspection) with original SVG diagrams, time estimates, mistakes, quality checkpoints, and learner progress tracking.
- **Test Gate:** End-to-end learner flow and glossary coverage tests.

## Phase 8: Optional AI Virtual Master Tailor + Deterministic Offline Assistant
**Deliverables:**
- **Baseline (Zero-Cost Offline Mode):** Deterministic Tailoring Knowledge-Base & Rule Assistant (searchable EN/HI/Hinglish guides, glossary, and fit troubleshooting) working with **zero LLM or API keys**.
- **Optional Configurable LLM Layer:** First-class support for **local open-weight models** (Ollama / llama.cpp / vLLM) plus optional user-configured OpenAI-compatible, Anthropic, or Gemini providers.
- Strict read-only tool-calling to verified calculation/QC/fabric endpoints (AI can never invent measurements or override pattern math).
- **Test Gate:** Offline mode tests (network disabled), local Ollama adapter tests, and safety/hallucination tests verifying refusal to fabricate measurements in EN/HI/Hinglish.

## Phase 9: 1:1 True-Scale PDF & Tiled Export Centre
**Deliverables:**
- `packages/pdf-engine`: Offline ReportLab engine generating all 7 PDFs (Measurement Sheet, Pattern Drafting Sheet, Full-Scale Tiled Cutting Pattern in `A4`/`A3`/`A0`, Fabric Sheet, Cutting Layout, Stitching Guide, Final QC Checklist).
- Exact `5 cm × 5 cm` and `2 in × 2 in` calibration squares, page grid assembly map, overlap glue tabs, alignment crosshairs, and authenticated ownership-checked downloads.
- **Test Gate:** Automated PDF coordinate scale verification (`5 cm == 141.732 pt ± 0.05 pt`) and tile boundary continuity tests.

## Phase 10: Self-Hosting Docker Package, Community Contribution System & Hardening
**Deliverables:**
- Order Management & Tailoring Studio Dashboard (optional workflow for home/boutique tailors).
- Complete documented **self-hosting Docker Compose** (`postgres`, `api`, `web`, optional `--profile local-ai` Ollama), `.env.example`, production secret startup guards, and backup/restore scripts.
- **Community Contribution System:** Garment template PR templates, automated pattern CI checks, physical toile validation sign-off forms, pattern peer-review tracker, and translation contribution pipeline.
- **Test Gate:** Full regression suite (unit + geometry + PDF scale + API isolation + license compatibility audit + Docker self-host smoke test).
