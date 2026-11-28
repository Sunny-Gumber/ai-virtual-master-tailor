<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Technical Architecture — NAVIC (Open-Source Virtual Master Tailor)

> **Implementation Scope Notice:** This document describes both the **implemented Phase 2 foundation** (currently open for review in PR #1 on branch `feat/phase-2-measurement-studio`, not yet merged to `main`) and the **planned architecture for Phases 3–10**. Every subsystem below is explicitly tagged as **[Implemented — PR #1]** or **[Planned — Phase X]**.

---

## 1. Guiding Principles & Honest Cost Boundaries

1. **Free & Open-Source Software (Zero Software Paywalls):** All core tailoring features—customer & measurement management, and planned parametric pattern drafting, seam-matching QC, fabric calculation, cutting layouts, stitching instructions, NAVIC beginner mode, and 1:1 printable PDFs—are developed as free open-source software with **no mandatory subscription, commercial license, or paid AI API**.
2. **Software Freedom vs. Operating & Hosting Costs:** Making software free and open-source does **not** eliminate infrastructure operating costs.
   - *Public Hosted Instances:* Any community-hosted public instance incurs real compute, bandwidth, storage, and backup costs, and may apply fair-use storage or rate limits and rely on transparent donations/sponsorships—never promising unlimited free hosting or unlimited free storage.
   - *Independent Self-Hosting:* Self-hosters pay only for their own hardware or modest VPS/storage/domain/backups (typically modest VPS costs for the deterministic core, or existing local hardware for offline home-studio use).
   - *Optional External AI Providers:* If a user or host configures an external AI provider (OpenAI-compatible, Anthropic, Gemini), that provider bills per-token fees directly. Built-in zero-API-fee alternatives (offline deterministic knowledge base, or local open-weight models via Ollama/llama.cpp on user-provided hardware) ensure AI fees are never required.
3. **Offline / Deterministic Core First:** All measurements, conversions, validation warnings, and planned drafting, fabric, layout, PDF, and structured stitching workflows execute **100% deterministically and locally** without external network or LLM calls.
4. **Public Platform ≠ Public Customer Data:** Public registration and open educational content never expose any user's customers, measurements, patterns, or exported PDFs. Strict `owner_user_id` isolation, Argon2id auth, RBAC, and audit logging protect every account.
5. **Strict 4-Way Measurement Separation:** Raw body measurements (`body_measurements_mm`), garment lengths/depths (`garment_measurements_mm`), wearing ease (`wearing_ease_mm`), and design ease (`design_ease_mm`) are stored separately in canonical millimetres (`mm`). Customer raw measurements are **never** silently modified.
6. **Clean License Boundaries:** Main web app (`AGPL-3.0-or-later`), planned standalone engines (`LGPL-3.0-or-later`), and documentation/educational assets (`CC-BY-SA-4.0`) remain strictly separated by directory scope.

---

## 2. Target System Architecture (Implemented + Planned Phases)

```mermaid
flowchart TB
    subgraph Client["Web Client (Next.js 15, React 19, TypeScript, Tailwind — AGPL-3.0-or-later)"]
        UI2["[PR #1] Auth, Customer Diary, Measurement Studio, Custom Fields, Settings"]
        UIPlan["[Planned P3–P10] Pattern Studio, Fabric/Marker Canvas, NAVIC Mode, PDF Centre"]
    end

    subgraph API["Backend API (FastAPI, Python 3.12 — AGPL-3.0-or-later)"]
        Auth["[PR #1] Auth (Argon2id + JWT), RBAC, Owner Isolation, Audit Logs"]
        CustAPI["[PR #1] Customer & Measurement Studio API (in/cm/mm, warnings, history, .vit XML)"]
        FutAPI["[Planned P3–P10] Garment/Design API, Community Templates API, Optional AI Orchestrator"]
    end

    subgraph Engines["[Planned P3–P9] Deterministic Offline Python Engines (LGPL-3.0-or-later)"]
        PatEng["[Planned P3] Parametric Pattern Drafting Engine + Shapely Offsets + QC"]
        FabEng["[Planned P4–P5] Fabric Calculator & Grainline-Safe Cutting Layout Engine"]
        PdfEng["[Planned P9] 1:1 Scale ReportLab PDF & A4/A3/A0 Tiling Engine"]
    end

    subgraph Content["[Planned P6–P10] Open Community Knowledge Base (CC-BY-SA-4.0)"]
        KB["Drafting Docs, NAVIC 14-Lesson Curriculum, Technical SVG Diagrams & Locales"]
        Contrib["Community Templates, Pattern Reviews & Physical Toile Validation Logs"]
    end

    subgraph Data["Self-Hostable Persistence & Storage"]
        PG[("PostgreSQL 16\n([PR #1] 6 Core Tables + [Planned] Incremental Alembic Migrations)")]
        Store[("[Planned P9] Private Local / Self-Hosted Export Storage")]
    end

    Client -->|HTTPS / JSON + SVG| API
    API --> Engines
    API --> Content
    API --> PG
    PdfEng --> Store
```

---

## 3. Subsystem Breakdown

### 3.1 Customer & Measurement Management `[Implemented — PR #1, Not Yet Merged]`
- Canonical storage in **millimetres (mm)** using `Decimal` arithmetic (`25.4 mm/in`, `10.0 mm/cm`).
- Four strictly separated JSONB buckets (`body_measurements_mm`, `garment_measurements_mm`, `wearing_ease_mm`, `design_ease_mm`) plus categorized `custom_measurements` and `fitting_notes`.
- Hard physical bounds validation plus non-destructive consistency warnings persisted without altering raw values.
- Immutable `measurement_history` snapshots with computed field-by-field before/after diffs.
- Interactive original anatomical Front / Back / Side SVG measurement diagrams with tape-placement guidance.
- XXE-safe (`defusedxml`) Seamly2D / OpenSloper `.vit` XML export and import.

### 3.2 Parametric Pattern Drafting Engine `[Planned — Phase 3, Not Started]`
- Pure deterministic Python package (`packages/pattern-engine`, `LGPL-3.0-or-later`).
- Every garment block will declare `garment_code`, `formula_version`, `method_reference`, `verification_status` (`community_draft` | `math_verified` | `toile_verified`), `required_measurements`, `EaseProfile`, and `SeamAllowanceProfile`.
- Explicit separation of `sew_path` (stitching lines/curves) vs. Shapely-offset `cut_path` (zero offset on fold edges), plus automated `PatternQCValidator` (seam matching `<= 2 mm`, sleeve-to-armhole ease bounds, dart apex clearance, polygon validity).
- Dedicated drafting modules per garment family across Priority 1 (Indian women's), Priority 2 (Western), and Priority 3 (Children's) garments.

### 3.3 Fabric Calculator & Cutting Layout Engine `[Planned — Phases 4–5, Not Started]`
- Geometry-driven calculations (`packages/fabric-engine`, `LGPL-3.0-or-later`) computed directly from generated `PatternPiece` cutting polygons across standard widths (`36"`, `44"`, `54"`, `58"`, `60"` + custom), fabric shrinkage, nap/one-way print rotation locks, and print repeat allowances—displaying all assumptions explicitly.
- Deterministic fold-line and grainline-safe marker placer (Shapely collision checks + interactive drag/lock/permitted-only rotation), with optional `Nestbolt` (`MIT`) irregular nesting adapter.

### 3.4 1:1 True-Scale PDF & Tiling Engine `[Planned — Phase 9, Not Started]`
- Offline ReportLab engine (`packages/pdf-engine`, `LGPL-3.0-or-later`) generating all 7 PDFs (`A4`, `A3`, `A0`) with exact PostScript-point coordinates (`1 mm = 2.834645669 pt`), `5 cm × 5 cm` and `2 in × 2 in` calibration squares, overlap glue tabs, and alignment crosshairs.

### 3.5 Optional AI Master Tailor & Offline Fallback `[Planned — Phase 8, Not Started]`
- **Baseline (Zero API Cost, Works Offline):** Deterministic Tailoring Knowledge-Base & Rule Assistant querying local `CC-BY-SA-4.0` lessons, EN/HI/Hinglish glossaries, and fit-troubleshooting checklists.
- **Optional Local Open-Weight Models:** Configurable Ollama / llama.cpp / vLLM integration for self-hosters with local compute.
- **Optional External Providers:** Configurable user-supplied OpenAI-compatible / Anthropic / Gemini keys (third-party API fees borne by the operator/user).
- **Guardrail:** Read-only tool access to verified calculation engines; prohibited from inventing measurements or overriding verified math.

---

## 4. Extensible Database Schema (PostgreSQL 16 + Alembic)

- **Implemented in PR #1 (`0001_phase2_core_schema.py`):**
  - `users`, `customers`, `measurement_records`, `measurement_history`, `custom_field_definitions`, `audit_logs` (with `schema_version` and `extension_metadata` JSONB hooks).
- **Planned Incremental Migrations (Phases 3–10 — Not Yet Created):**
  - *Phase 3:* `garments`, `garment_designs`, `pattern_templates`, `drafting_formulas`, `pattern_versions`, `pattern_pieces`.
  - *Phases 4–5:* `fabric_types`, `fabric_calculations`, `cutting_layouts`.
  - *Phases 6–7:* `stitching_instructions`, `tutorials`, `learner_progress`.
  - *Phases 9–10:* `orders`, `exports`, and community contribution metadata (`community_submissions`, `pattern_reviews`, `toile_validations`, `translation_packs`).

---

## 5. Security, Privacy & Self-Hosting Architecture

- **Implemented in PR #1:** Argon2id hashing, JWT access/refresh tokens, RBAC (`admin`, `tailor`, `boutique_staff`, `learner`), owner-scoped `404` customer/measurement isolation, Pydantic v2 validation, `defusedxml`, and append-only `audit_logs`.
- **Implemented in PR #2:** GitHub Actions CI with Gitleaks full-history secret scanning, DCO 1.1 verification, and automated dependency license checks.
- **Planned (Phases 9–10):** Production startup guard rejecting default `JWT_SECRET_KEY`, endpoint rate limiting, authenticated private export streaming, documented production `docker-compose.yml` + `.env.example` + optional `--profile local-ai` Ollama profile, and `pg_dump` backup/restore scripts.

---

## 6. Community Contribution Architecture `[Planned — Phases 3–10]`

1. **Git/PR Workflow (Active via `CONTRIBUTING.md` + DCO 1.1)** expanding into structured community folders in later phases:
   - Garment templates & documented drafting formulas (`community/templates/` + `packages/pattern-engine/`) gated by automated multi-body-shape geometry & seam-matching CI tests.
   - Physical toile/muslin validation logs (`community/validations/`, `CC-BY-SA-4.0`) using anonymized test measurements to promote blocks from `community_draft` → `math_verified` → `toile_verified`.
   - NAVIC beginner lessons, technical SVG diagrams, and multilingual locale packs (`packages/knowledge-base/`, `CC-BY-SA-4.0`).
2. **Strict Privacy Isolation:** Community contribution datasets are strictly public educational/template artifacts and never intersect with private customer measurement tables.
