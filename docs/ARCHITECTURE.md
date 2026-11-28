# Technical Architecture — AI Virtual Master Tailor

## 1. High-Level System Architecture

```mermaid
flowchart TB
    subgraph Client["Web Client (Next.js App Router, React, TypeScript, Tailwind CSS)"]
        UI["15 Core Pages + NAVIC Beginner Mode"]
        SVG["Interactive Pattern & Marker SVG Canvas"]
        AIUI["Contextual AI Master Tailor Drawer (EN / HI / Hinglish)"]
    end

    subgraph API["Backend API Layer (FastAPI, Python 3.12)"]
        Auth["Auth & RBAC (JWT + Argon2 + Audit Log)"]
        CustAPI["Customer & Measurement Service (cm/in, validation, .vit/.smis)"]
        DesignAPI["Garment Library & Design Customization Service"]
        OrderAPI["Order, Business Dashboard & Export Authorization"]
        AIOrch["AI Master Tailor Orchestrator (Provider-Agnostic LLM + RAG + Verified Tools)"]
    end

    subgraph Engines["Pure Deterministic Python Domain Engines"]
        PatEng["Parametric Pattern Drafting Engine\n(Documented Formulas + Bézier + Shapely Offsets + QC Checks)"]
        FabEng["Fabric Requirement & Cutting Layout Engine\n(Piece Geometry + Width + Nap/Print + Fold/Grainline Marker)"]
        PdfEng["1:1 Scale PDF & Tiling Engine\n(ReportLab A4/A3/A0 + 5cm Calibration Square + Alignment Marks)"]
        KB["Documented Tailoring Knowledge Base\n(Drafting Methods, Stitching Steps, NAVIC Lessons, EN/HI/Hinglish)"]
    end

    subgraph Data["Persistence & Storage"]
        PG[("PostgreSQL 16\n(17 Domain Entities + Audit Logs)")]
        Store[("Private Object/File Storage\n(Signed Export Downloads)")]
    end

    Client -->|HTTPS / JSON + SVG| API
    API --> Engines
    API --> PG
    PdfEng --> Store
    AIOrch -->|Read-Only Tool Calls| PatEng
    AIOrch -->|Read-Only Tool Calls| FabEng
    AIOrch -->|Retrieve Verified Docs| KB
```

### Key Architectural Invariants

1. **Single Source of Truth for Geometry:** Pattern pieces are computed deterministically in `packages/pattern-engine` from `(measurements_snapshot, garment_template_version, design_options, ease_config, seam_allowance_config)`. Every generated pattern stores the exact `measurement_id`, `template_version`, and `formula_version` used.
2. **Strict Separation of Sewing Line vs. Cutting Line:** Every pattern piece maintains an explicit `sew_outline` (stitching polygon/curves) and a derived `cut_outline` computed by offsetting each edge by its specific edge allowance (standard seam, hem fold, facing, or zero on-fold edge).
3. **AI Cannot Override Math:** The AI Master Tailor calls verified calculation tools (`get_pattern_summary`, `check_pattern_qc`, `calculate_fabric`, `explain_formula`) and retrieves documented lessons via RAG. It is architecturally prohibited from inventing body measurements or mutating verified cutting dimensions.
4. **Customer Data Isolation:** Every customer, measurement record, pattern version, order, and exported PDF is scoped by `owner_user_id` / `tenant_id`, enforced in database queries and export authorization middleware.

---

## 2. Parametric Pattern Drafting Engine (`packages/pattern-engine`)

### 2.1 Core Data Model
- **`MeasurementSet`**: Canonical internal storage in **millimetres (mm)** (float precision) with lossless cm/inch conversion at the API/UI boundary. Never infers missing measurements from age or standard size charts—returns explicit `MissingMeasurementError` listing required fields.
- **`DraftingFormulaSpec`**: Every garment module declares:
  - `garment_code`, `formula_version`, `method_reference` (e.g., *ITI Dress Making / Classic Indian Master Tailor Block*, *Winifred Aldrich Metric Pattern Cutting*), `verification_status` (`draft` | `math_verified` | `toile_verified`).
  - `required_measurements` and `optional_measurements`.
  - Explicit `EaseProfile` (`snug`, `fitted`, `regular`, `comfort`, `loose` + custom overrides).
  - Explicit `SeamAllowanceProfile` (side seam, shoulder, armhole, neckline, waist, hem, slit fold).
- **`PatternPiece`**:
  - `id`, `name`, `cut_quantity`, `cut_on_fold` (bool + fold edge reference), `fabric_role` (`main` | `lining` | `contrast` | `interfacing`), `mirror_pair` (bool).
  - `sew_path` (ordered line segments & cubic Béziers), `cut_path` (Shapely-offset polygon with proper corner treatment & zero offset on fold edge).
  - `grainline` (start/end vector + allowed rotations: `0°` only for napped/one-way print, `0°/180°` for non-napped, `45°` for bias strips/churidar).
  - `notches` (armhole front single / back double, waist, hip, slit start, shoulder, sleeve cap apex, dart legs).
  - `darts`, `pleats`, `gather_zones`, `fold_lines`, `dimension_labels`, `annotations`.
- **`StitchingSeam`**: Explicit pairs of edges across pieces (e.g., `front_bodice.side_seam ↔ back_bodice.side_seam`, `sleeve.cap_curve ↔ front_armhole + back_armhole`).

### 2.2 Built-In Quality Control (`PatternQCValidator`)
Runs automatically before finalizing any pattern and returns structured `errors` (blocking) and `warnings` (advisory):
1. **Measurement Sanity Checks:** E.g., `upper_bust <= bust + tolerance`, `waist < hip` (or warning for apple body shape), `shoulder_width` vs. `bust` ratio, `crotch_depth` vs. `outseam - inseam`.
2. **Seam Matching Checks:** Compares exact curve/edge lengths of joined seams (side seams, shoulder seams, princess panel seams, pant inseams/outseams) within configurable tolerance (default `±2 mm`).
3. **Sleeve-to-Armhole Compatibility:** Verifies `sleeve_cap_arc_length - total_armhole_arc_length` falls within target sleeve-head ease range (typically `+15 mm` to `+35 mm` for woven Indian kurtis/blouses, `+0 mm` to `+15 mm` for loose sleeves).
4. **Neckline & Dart Checks:** Ensures front/back neck widths match at the shoulder point, back neck depth doesn't exceed upper-back stability without a tie/dori warning, and bust dart apex stops `20–25 mm` away from the bust point.
5. **Completeness & Seam Allowance Consistency:** Verifies all required pieces (e.g., front, back, sleeve, neck facing/bias strip, salwar belt, kali/panel) are present and joined seams share consistent seam allowances.

### 2.3 Garment Library Drafting Architecture (No Generic One-Size-Fits-All Formula)
Each garment family has its own dedicated drafting module:
- **Priority 1 — Indian Women's Garments:**
  - *Kurti / Kameez Family:* Straight-Cut Kurti, Punjabi Suit (Kameez + Salwar), A-Line Kurti (flared hem with balanced side-hem lift), Anarkali Suit (yoke + calculated `N`-panel kalis matching waist & flare circumference), Pakistani Suit (longer straight/relaxed drape with wide sleeves).
  - *Indian Bottoms Family:* Simple Salwar (belt + pleated main legs + paincha), Patiala Salwar (deep belt + high-ratio multi-pleat gher + inner kali), Churidar (45° true-bias lower leg with calculated knee/calf/ankle ease + churi length extension), Palazzo (waist-to-hip shaping + wide flare), Cigarette Pants (fitted trouser block with front/back crotch extensions, waist darts, ankle taper & side slit).
  - *Blouse Family:* Classic 4-Dart Saree Blouse (back hook/front hook, armhole dart, bust point placement), Princess-Cut Blouse (dart manipulation transferring waist + side/armhole suppression into smooth princess seam), Ladies' Shirt / Basic Blouse.
  - *Skirts & Drapes:* Lehenga (paneled kali or circular calculation), Flared/Straight Skirt, Dupatta (hem/border & corner miter calculation).
- **Priority 2 — Western Garments:** Women's shirts, trousers, jeans, dresses, skirts, tops, jackets, men's shirts, men's trousers.
- **Priority 3 — Children's Clothing:** Baby frocks, children's dresses, shirts, pants, school uniforms (with safety & growth-ease options).

---

## 3. Fabric Calculator & Cutting Layout Engine (`packages/fabric-engine`)

### 3.1 Geometry-Driven Fabric Requirement Calculation
Never relies on hardcoded "2.5 metres for every kurti" tables. Instead:
1. Takes the **actual generated `PatternPiece` cutting outlines** (including seam & hem allowances and cut quantities).
2. Unfolds `cut_on_fold` pieces when single-layer layout is selected, or keeps half-width pieces pinned to the fold edge when folded-width (`fabric_width / 2`) layout is selected.
3. Enforces fabric rules:
   - Supported widths: `36"`, `44"`, `54"`, `58"`, `60"` (and custom width in inches/cm).
   - **Nap / One-way print:** Locks rotation to `0°` only (no `180°` flip).
   - **Print repeat & plaid matching:** Adds repeat-rounding buffer per matched panel.
   - **Shrinkage & straightening allowance:** Fabric-type dependent (e.g., 5–8% cotton/rayon pre-wash allowance, 2–3% silk/linen, 0–1% polyester) — **all assumptions explicitly itemized in output**.
4. Separates yardage by `fabric_role`: **Main fabric**, **Lining (astar)**, **Contrast/piping/border**, plus **Extra allowance** and **True cutting wastage %** (`1 - total_piece_area / total_fabric_area`).

### 3.2 Cutting Layout (Marker) Engine
- Places real piece polygons onto the fabric rectangle (`usable_width = fabric_width - 2 * selvedge`) using deterministic shelf/skyline + polygon collision checks (via Shapely) that strictly respect:
  - Fold edge alignment for `cut_on_fold` pieces.
  - Grainline lock (`0°` for napped/directional, `0°/180°` for non-directional, `45°` for bias).
  - Minimum cutting clearance gap.
- Interactive frontend controls: drag/reposition pieces, rotate only when permitted by grainline/nap rules (with clear explanation if blocked), lock individual pieces, live wastage recalculation, and printable marker sheet.
- Optional Phase 5B plugin adapter for **Nestbolt (MIT)** for advanced true-shape irregular nesting on multi-garment batch markers.

---

## 4. 1:1 True-Scale PDF & Tiling Engine (`packages/pdf-engine`)

Built with **ReportLab** using exact PostScript point coordinates (`1 mm = 2.834645669 pt`):
- **Supported Exports:**
  1. Customer Measurement Sheet (with date, units, body notes, and diagram reference).
  2. Pattern Drafting Sheet (scaled overview + formula audit table + QC summary).
  3. Full-Scale Cutting Pattern in **A4**, **A3**, and **A0 / Plotter** formats.
  4. Fabric Requirement Sheet (with explicit assumptions).
  5. Fabric Cutting Layout Sheet.
  6. Illustrated Step-by-Step Stitching Guide.
  7. Final Quality Inspection Checklist.
- **Tiling Accuracy Features (A4 / A3):**
  - 10 mm printable margin + 15 mm overlap glue tab.
  - Column/Row grid badges (`A1`, `A2`, `B1`, `B2`...) and mini assembly map on Page 1.
  - Corner registration crosshairs (`+`) and trim lines.
  - **100% Scale Calibration Square:** Exact `5 cm × 5 cm` and `2 in × 2 in` box verified by automated PDF coordinate tests.

---

## 5. AI Virtual Master Tailor & NAVIC Learning Architecture

### 5.1 AI Master Tailor (`services/api/ai/`)
- **Provider-Independent Adapter:** Supports OpenAI-compatible APIs, Anthropic, Google Gemini, and self-hosted Ollama via configuration (`LLM_PROVIDER`, `LLM_MODEL`, `LLM_BASE_URL`, `LLM_API_KEY`). Includes a deterministic **Offline Knowledge-Base Assistant** fallback when no external LLM key is configured.
- **Grounded Context Injection:** Automatically receives the active garment, customer measurements (user-authorized session only), current pattern piece dimensions, QC warnings, and fabric calculation breakdown.
- **Strict Tool-Calling:** All calculations (`armhole_depth`, `dart_intake`, `fabric_estimate`, `fit_troubleshooting`) execute through verified Python engine functions.
- **Multilingual Support:** English, Hindi (Devanagari), and Hinglish—matching the user's chosen language or message language, always explaining technical terms (e.g., *armhole / muddha*, *ease / loosing*, *dart / plate*, *grainline / seedha-ultha dhaga*, *bias / ureb*) in beginner-friendly prose.

### 5.2 NAVIC Mode (No-Experience Virtual Assistant for Individual Clothing)
- Skill-level selector stored in user profile (`complete_beginner`, `basic_cutting`, `basic_stitching`, `experienced_tailor`).
- Progressively adapts UI terminology (tooltips explaining every tailoring term in plain language) and unlocks the 14-module structured curriculum from essential tools & fabric identification through machine operation, practice seams, cutting safely, sewing complete garments, and final garment inspection—each with original SVG diagrams, time estimates, tools needed, common mistakes, and quality checkpoints.

---

## 6. Database Schema Design (17 Core Entities, PostgreSQL 16)

All tables use UUID primary keys, `created_at` / `updated_at` timestamps, and strict `owner_user_id` scoping for customer privacy.

| # | Entity | Key Fields & Relationships |
|---|---|---|
| 1 | `users` | `id`, `email`, `password_hash` (Argon2id), `full_name`, `role` (`admin`, `tailor`, `boutique_staff`, `learner`), `skill_level` (NAVIC), `preferred_unit` (`cm`/`in`), `preferred_language` (`en`/`hi`/`hinglish`), `is_active` |
| 2 | `customers` | `id`, `owner_user_id` (FK), `full_name`, `phone`, `email`, `gender_preference`, `age_group`, `fitting_preference`, `notes`, `is_archived` |
| 3 | `measurements` | `id`, `customer_id` (FK), `unit_entered`, `height_mm`, `weight_kg`, `bust_mm`, `upper_bust_mm`, `under_bust_mm`, `waist_mm`, `hip_mm`, `shoulder_width_mm`, `front_neck_depth_mm`, `back_neck_depth_mm`, `armhole_mm`, `sleeve_length_mm`, `upper_arm_mm`, `elbow_mm`, `wrist_mm`, `kurti_length_mm`, `shirt_length_mm`, `salwar_length_mm`, `inseam_mm`, `outseam_mm`, `thigh_mm`, `knee_mm`, `ankle_mm`, `crotch_depth_mm`, `custom_fields_json`, `validation_warnings_json`, `notes`, `is_current` |
| 4 | `measurement_history` | `id`, `customer_id` (FK), `measurement_id` (FK), `snapshot_json`, `changed_by_user_id`, `change_reason`, `recorded_at` |
| 5 | `garments` | `id`, `slug`, `name`, `category` (`indian_women`, `western`, `children`), `priority_tier` (1/2/3), `difficulty_level`, `description`, `required_measurements_json`, `default_ease_json`, `verification_status` |
| 6 | `garment_designs` | `id`, `owner_user_id`, `customer_id`, `garment_id`, `title`, `neck_style`, `sleeve_style`, `sleeve_length_style`, `garment_length_style`, `slit_style`, `fit_profile`, `waist_shape`, `dart_config_json`, `pleat_config_json`, `pocket_config_json`, `collar_style`, `cuff_style`, `border_config_json`, `embroidery_zones_json` |
| 7 | `pattern_templates` | `id`, `garment_id`, `template_code`, `method_reference`, `active_formula_version`, `schema_json` |
| 8 | `drafting_formulas` | `id`, `pattern_template_id`, `formula_version`, `formula_name`, `expression_doc`, `reference_source`, `verification_status`, `changelog` |
| 9 | `pattern_versions` | `id`, `owner_user_id`, `customer_id`, `measurement_id` (FK — immutable ref), `garment_design_id` (FK), `pattern_template_id`, `formula_version`, `ease_config_json`, `seam_allowance_config_json`, `qc_report_json`, `svg_bundle_ref`, `status` |
| 10 | `pattern_pieces` | `id`, `pattern_version_id` (FK), `piece_code`, `name`, `fabric_role`, `cut_quantity`, `cut_on_fold`, `mirror_pair`, `sew_geometry_json`, `cut_geometry_json`, `grainline_json`, `notches_json`, `annotations_json`, `area_sq_mm`, `bbox_json` |
| 11 | `fabric_types` | `id`, `slug`, `name`, `weave_type`, `default_shrinkage_pct`, `has_nap_default`, `recommended_needle`, `recommended_seam_allowance_mm`, `beginner_notes` |
| 12 | `fabric_calculations` | `id`, `pattern_version_id`, `fabric_type_id`, `fabric_width_mm`, `garment_count`, `has_nap`, `print_repeat_mm`, `matching_required`, `main_metres`, `lining_metres`, `contrast_metres`, `extra_allowance_metres`, `total_metres`, `wastage_pct`, `assumptions_json` |
| 13 | `cutting_layouts` | `id`, `fabric_calculation_id`, `pattern_version_id`, `fabric_width_mm`, `used_length_mm`, `fold_mode`, `placements_json` (x, y, rotation, locked), `wastage_pct`, `svg_ref` |
| 14 | `stitching_instructions` | `id`, `garment_id`, `step_number`, `phase` (`prep`, `cutting`, `stitching`, `finishing`, `qc`), `title`, `instructions_en`, `instructions_hi`, `instructions_hinglish`, `diagram_svg_key`, `tools_json`, `estimated_minutes`, `common_mistakes_json`, `checkpoint_text` |
| 15 | `tutorials` | `id`, `slug`, `track` (`navic`, `garment_specific`, `technique`), `lesson_order`, `skill_level`, `title`, `content_markdown`, `diagram_svg_key`, `video_url`, `tools_json`, `estimated_minutes`, `mistakes_json`, `checkpoints_json` |
| 16 | `orders` | `id`, `owner_user_id`, `customer_id`, `pattern_version_id`, `fabric_calculation_id`, `order_number`, `status` (`draft`, `measured`, `drafted`, `cutting`, `stitching`, `fitting`, `completed`, `delivered`), `due_date`, `price_amount`, `currency`, `notes` |
| 17 | `exports` | `id`, `owner_user_id`, `customer_id`, `pattern_version_id`, `export_type` (`measurement_sheet`, `drafting_sheet`, `tiled_pattern`, `fabric_sheet`, `cutting_layout`, `stitching_guide`, `qc_checklist`), `paper_size` (`A4`, `A3`, `A0`), `storage_path`, `sha256`, `created_at` |
| + | `audit_logs` | `id`, `user_id`, `action`, `resource_type`, `resource_id`, `ip_address`, `metadata_json`, `created_at` |

---

## 7. Security, Privacy & Compliance Architecture

- **Authentication:** Email/password with Argon2id hashing, short-lived JWT access tokens + HTTP-only refresh cookies, password policy & rate limiting.
- **RBAC:** Role matrix (`admin`, `tailor`, `boutique_staff`, `learner`) enforced via FastAPI dependency guards.
- **Customer Data Isolation:** Every API endpoint verifies `resource.owner_user_id == current_user.id` (or organization/boutique scope). Customer measurements are never publicly indexed or accessible via unauthenticated URLs.
- **Export Authorization:** Exported PDFs are stored outside public static roots and streamed only through authenticated, ownership-checked download endpoints.
- **Validation & Audit:** Strict Pydantic v2 schemas for all measurement/design inputs; append-only `audit_logs` on measurement reads/writes, pattern generation, and PDF exports; automated PostgreSQL `pg_dump` backup script in `infra/docker/`; built-in Privacy Policy and Terms & Conditions pages.
