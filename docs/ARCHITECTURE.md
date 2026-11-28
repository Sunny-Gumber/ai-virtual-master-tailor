# Technical Architecture — NAVIC (Open-Source Virtual Master Tailor)

## 1. Guiding Principles & Architectural Invariants

NAVIC is designed from the ground up as a **public, free, open-source, self-hostable digital tailoring & garment-construction platform**:

1. **Zero Paywalls & Zero Mandatory Paid APIs:** Every core tailoring capability—user registration, customer profiles, measurements, consistency validation, parametric pattern drafting, seam-matching QC, fabric calculation, grainline-safe cutting layout, step-by-step stitching guides, NAVIC beginner mode, and 1:1 tiled PDF export—works **100% free with zero subscription and zero external paid API keys**.
2. **Offline / Deterministic Core First:** All mathematical, geometric, fabric, layout, PDF, and educational workflows run **deterministically and locally** without requiring internet access or any AI model.
3. **Optional, Provider-Independent AI (Local Models Supported):** AI tutoring is strictly optional. When unconfigured, NAVIC automatically runs a **Deterministic Tailoring Knowledge-Base & Rule Assistant**. When enabled, self-hosters or users can connect **local open-weight models** (Ollama, llama.cpp, vLLM) or any configurable provider—and the AI is architecturally prohibited from inventing measurements or overriding verified math.
4. **Public Platform ≠ Public Customer Data:** Anyone can access the public website, browse open educational tutorials, and register an account—**while every customer profile, body measurement, pattern version, and exported PDF stays strictly private and isolated to its owning account (`owner_user_id`)**.
5. **Single Source of Truth for Geometry:** Pattern pieces are computed deterministically in `packages/pattern-engine` from `(measurements_snapshot, garment_template_version, design_options, ease_config, seam_allowance_config)`. Every generated pattern stores the exact `measurement_id`, `template_version`, and `formula_version` used.
6. **Strict 4-Way Measurement Separation:** Raw body measurements (`body_measurements_mm`), finished garment lengths/depths (`garment_measurements_mm`), wearing ease (`wearing_ease_mm`), and design ease (`design_ease_mm`) are stored separately in canonical millimetres (`mm`). Customer raw measurements are **never** silently altered.
7. **Self-Hosting & Zero Proprietary Lock-In:** Docker Compose + PostgreSQL 16 + local private filesystem storage is the primary deployment target so any individual tailor, boutique, fashion school, or community center can host NAVIC independently.

---

## 2. High-Level System Architecture

```mermaid
flowchart TB
    subgraph Client["Public Web Client (Next.js App Router, React, TypeScript, Tailwind — AGPL-3.0)"]
        UI["Mobile-First Tailoring Studio + NAVIC Beginner Mode"]
        SVG["Interactive Anatomical Diagrams, Pattern & Marker SVG Canvas"]
        AIUI["Optional AI / Offline Knowledge-Base Assistant (EN / HI / Hinglish)"]
    end

    subgraph API["Backend API Layer (FastAPI, Python 3.12 — AGPL-3.0)"]
        Auth["Auth & RBAC (Argon2id + JWT + Strict Owner Isolation + Audit Log)"]
        CustAPI["Customer & Measurement Service (in/cm/mm, warnings, history, .vit XML)"]
        DesignAPI["Garment Library, Customization & Community Templates Service"]
        OrderAPI["Order Tracking & Authenticated Export Streaming"]
        AIOrch["Optional AI Orchestrator (Offline Rule/RAG Fallback | Local Ollama | Configurable LLM)"]
    end

    subgraph Engines["100% Deterministic Offline-Capable Python Engines (LGPL-3.0)"]
        PatEng["Parametric Pattern Drafting Engine\n(Documented Formulas + Bézier + Shapely Offsets + QC Checks)"]
        FabEng["Fabric Requirement & Cutting Layout Engine\n(Piece Geometry + Width + Nap/Print + Fold/Grainline Marker)"]
        PdfEng["1:1 Scale PDF & Tiling Engine\n(ReportLab A4/A3/A0 + 5cm Calibration Square + Alignment Marks)"]
    end

    subgraph Content["Open Community Knowledge Base (CC BY-SA 4.0)"]
        KB["Documented Drafting Methods, NAVIC Lessons, SVG Diagrams & EN/HI/Hinglish Locales"]
        Contrib["Community Garment Templates, Pattern Reviews & Physical Toile Validations"]
    end

    subgraph Data["Self-Hostable Persistence & Private Storage"]
        PG[("PostgreSQL 16\n(Extensible Domain Schema + Audit Logs)")]
        Store[("Private Local / Self-Hosted Storage\n(Auth-Gated Export Downloads)")]
    end

    Client -->|HTTPS / JSON + SVG| API
    API --> Engines
    API --> Content
    API --> PG
    PdfEng --> Store
    AIOrch -->|Read-Only Verified Tools| PatEng
    AIOrch -->|Read-Only Verified Tools| FabEng
    AIOrch -->|Offline Search / RAG| KB
```

---

## 3. Core Domain Engines (Deterministic & Offline-Capable)

### 3.1 Customer & Measurement Engine (Implemented in Phase 2 — PR #1)
- Canonical internal storage in **millimetres (mm)** using exact `Decimal` conversion (`25.4 mm/in`, `10.0 mm/cm`).
- Strict separation of **Body Measurements**, **Garment Lengths & Depths**, **Wearing Ease**, **Design Ease**, and categorized **Custom Measurements**.
- Non-destructive consistency & proportion warnings persisted alongside records without ever modifying user inputs.
- Immutable `measurement_history` snapshots with field-by-field before/after diffs.
- Interactive original SVG Front / Back / Side measurement diagrams with tape-placement guidance.
- Clean `.vit`/`.smis` XML interchange with Seamly2D and OpenSloper (`defusedxml` XXE-safe).

### 3.2 Parametric Pattern Drafting Engine (`packages/pattern-engine` — Phase 3+)
- **Formula Traceability:** Every garment module declares `garment_code`, `formula_version`, `method_reference` (e.g., *ITI Dress Making / Classic Indian Master Tailor System*, *Winifred Aldrich Metric Pattern Cutting*), `verification_status` (`community_draft` | `math_verified` | `toile_verified`), `required_measurements`, `EaseProfile`, and `SeamAllowanceProfile`.
- **Sewing vs. Cutting Geometry:** Maintains an explicit `sew_path` (ordered lines & cubic Béziers) and derives `cut_path` via **Shapely** offsetting with explicit miter limits and zero offset along `cut_on_fold` edges.
- **Stitching Graph & Automated Quality Control (`PatternQCValidator`):**
  - Verifies joined seam lengths (`<= 2 mm` default tolerance), sleeve-cap ease bounds against armhole arc length, front/back neck shoulder width alignment, bust-dart apex clearance (`20–25 mm`), polygon validity, and completeness of required pieces.
- **Dedicated Drafting Logic per Garment Family:**
  - *Priority 1 (Indian Women's):* Punjabi suit, straight-cut kurti, A-line kurti, Anarkali suit, Pakistani suit, simple salwar, Patiala salwar, churidar (45° true bias), palazzo, cigarette pants, ladies' shirt, basic blouse, princess-cut blouse, classic 4-dart saree blouse, lehenga, skirt, dupatta.
  - *Priority 2 (Western):* Women's shirts, trousers, jeans, dresses, skirts, tops, jackets; Men's shirts & trousers.
  - *Priority 3 (Children's):* Baby frocks, children's dresses, shirts, pants, school uniforms.

### 3.3 Fabric Calculator & Cutting Layout Engine (`packages/fabric-engine` — Phases 4–5)
- Geometry-driven calculations from actual generated `PatternPiece` cutting outlines—never fixed generic yardage tables.
- Supports fabric widths `36"`, `44"`, `54"`, `58"`, `60"` + custom widths, fabric shrinkage, nap/one-way print rotation locks (`0°` only), print repeats, and matching allowances.
- Separates **Main**, **Lining (astar)**, **Contrast**, **Extra allowance**, **Total metres**, **Wastage %**, and itemized **Assumptions**.
- Deterministic fold-line & grainline-safe marker placer (Shapely collision + interactive drag/lock/permitted-only rotation), with optional **Nestbolt (MIT)** adapter for irregular multi-piece nesting.

### 3.4 1:1 True-Scale PDF & Tiling Engine (`packages/pdf-engine` — Phase 9)
- Built with **ReportLab** using exact PostScript point coordinates (`1 mm = 2.834645669 pt`).
- Generates all 7 PDFs (Measurement Sheet, Pattern Drafting Sheet, Tiled Full-Scale Cutting Pattern in `A4`/`A3`/`A0`, Fabric Requirement Sheet, Cutting Layout, Stitching Instructions, Final QC Checklist) with `5 cm × 5 cm` and `2 in × 2 in` calibration squares and registration crosshairs.

---

## 4. Optional AI Master Tailor & Deterministic Offline Fallback

- **Default Zero-Cost Offline Mode:** Works with **zero external API keys**. Uses local full-text/BM25 search over the `CC BY-SA 4.0` tailoring knowledge base (`packages/knowledge-base`) + direct deterministic tool execution (measurement check explanations, formula walkthroughs, fit troubleshooting checklists, and EN/HI/Hinglish glossary lookups).
- **Optional Local Open-Weight Models:** First-class configuration for **Ollama** (`LLM_PROVIDER=ollama`, `LLM_BASE_URL=http://ollama:11434`, e.g., Llama / Mistral / Qwen / Gemma open models) or **llama.cpp / vLLM**—zero per-token cost and complete data privacy for self-hosters.
- **Optional External Providers:** Provider-independent adapter also supports user-supplied OpenAI-compatible, Anthropic, or Gemini keys when explicitly configured.
- **Strict Grounding Guardrails:** The assistant accesses verified pattern/fabric tools read-only and is prohibited from inventing body measurements or altering verified cutting math.

---

## 5. Extensible Database Architecture (PostgreSQL 16)

Rather than prematurely hardcoding every future table before its phase, the schema evolves cleanly through versioned Alembic migrations while preserving full extensibility:

- **Implemented in Phase 2 (`0001_phase2_core_schema.py`):**
  - `users` (Argon2id credentials, RBAC role, NAVIC skill level, unit/language prefs)
  - `customers` (strictly scoped to `owner_user_id`, fitting prefs, `extension_metadata`)
  - `measurement_records` (4 separated JSONB mm buckets + `custom_measurements` + `validation_warnings` + `schema_version` + `extension_metadata`)
  - `measurement_history` (immutable snapshots + field-by-field diffs)
  - `custom_field_definitions` (reusable tailor-defined fields)
  - `audit_logs` (append-only auth, data access, and export trail)
- **Planned Incremental Migrations (Phases 3–10):**
  - *Phase 3:* `garments`, `garment_designs`, `pattern_templates`, `drafting_formulas`, `pattern_versions`, `pattern_pieces` (linked immutably to `measurement_record_id` & `formula_version`).
  - *Phases 4–5:* `fabric_types`, `fabric_calculations`, `cutting_layouts`.
  - *Phases 6–7:* `stitching_instructions`, `tutorials`, `learner_progress`.
  - *Phases 9–10:* `orders`, `exports`, plus community contribution tables (`community_submissions`, `pattern_reviews`, `toile_validations`, `translation_packs`).

---

## 6. Security, Privacy & Self-Hosting Architecture

- **Strict User & Customer Isolation:** Public registration never exposes any user's customers, measurements, patterns, or exports. Every private resource query filters by `owner_user_id == current_user.id` and returns `404` for unauthorized IDs to prevent enumeration.
- **Authentication & RBAC:** Argon2id password hashing, JWT access/refresh tokens, RBAC roles (`admin`, `tailor`, `boutique_staff`, `learner`), strong input validation (Pydantic v2), and append-only `audit_logs`.
- **Private File Storage:** Exported PDFs live outside public static roots on local/self-hosted disk (or optional self-hosted MinIO) and stream exclusively through authenticated, ownership-verified endpoints.
- **Self-Hosting via Docker Compose (`infra/docker/`):**
  - Documented `docker-compose.yml` running `postgres:16-alpine`, `api` (FastAPI), `web` (Next.js), and an optional `ollama` profile (`--profile local-ai`), plus `.env.example`, startup guards rejecting dev secrets in production, and PostgreSQL `pg_dump` backup/restore scripts.

---

## 7. Community Contribution System Design

To realize NAVIC's long-term vision as a global open-source tailoring commons, all educational and garment-drafting knowledge is structured for safe, verifiable community contributions:

1. **Git / Pull Request Workflow (Immediate) + Future Web Contribution Portal:**
   - **Garment Templates & Drafting Formulas (`community/templates/`):** Standard manifest (`garment.yaml`) + Python drafting module + documented source method + multi-body-shape test fixture JSON.
   - **Automated CI Quality Gate:** Every submitted template must pass formula unit tests, Shapely polygon validity, seam-length matching (`<= 2 mm`), sleeve-to-armhole ease checks, and 1:1 PDF scale checks before merge.
   - **Pattern Peer Reviews & Physical Toile Validations (`community/validations/`):** Structured JSON/Markdown reports documenting test body measurements, fabric used, seam accuracy, fit observations, and reviewer credit—required to promote a pattern from `community_draft` → `math_verified` → `toile_verified`.
   - **Tutorials & Technical SVG Diagrams (`packages/knowledge-base/tutorials/`):** Beginner-friendly Markdown lessons + clean original SVG illustrations licensed under `CC BY-SA 4.0`.
   - **Translations (`packages/knowledge-base/locales/`):** Structured locale files (`en`, `hi`, `hinglish`, extensible to Punjabi, Tamil, Telugu, Marathi, Bengali, Gujarati, Urdu, Spanish, French, etc.) with tailoring terminology glossaries.
2. **Privacy Boundary:** Community contributions are strictly public educational/template artifacts and are completely isolated from private customer measurement tables.
