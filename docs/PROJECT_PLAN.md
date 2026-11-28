# Phased Project Plan — AI Virtual Master Tailor

Each phase delivers a **working, end-to-end tested vertical slice**—never empty UI placeholders. No phase moves forward until its unit, geometry, API, and UI checks pass.

---

## Phase 1: Research, Repository & Technical Architecture *(Completed)*
- [x] Create private GitHub repository (`Sunny-Gumber/ai-virtual-master-tailor`).
- [x] Inspect actual open-source repositories (`Seamly2D`, `OpenSloper`, `FreeSewing`, `GarmentCode`, `OpenPattern`, `Patro`, `Nestbolt`) for licenses, architectures, and reuse decisions.
- [x] Finalize technical architecture, 17-entity PostgreSQL schema, security/privacy design, risk register, and license inventory.

## Phase 2: Platform Foundation, Auth/RBAC & Measurement Management Studio
**Deliverables:**
- Monorepo scaffold (`apps/web`, `services/api`, `packages/pattern-engine`, `packages/fabric-engine`, `packages/pdf-engine`, `infra/docker`).
- PostgreSQL + SQLAlchemy 2 + Alembic migrations for all 17 core entities + `audit_logs`.
- Secure JWT + Argon2id auth, RBAC, customer data isolation, Privacy Policy & Terms pages.
- Full Customer Management & Measurement Studio:
  - All 25+ standard body measurements + custom tailor-defined fields.
  - Lossless `cm` ↔ `in` toggling (stored internally in `mm`).
  - Automatic measurement history snapshots & diff view.
  - Real-time sanity & proportion warnings (never assuming measurements from age/size).
  - Interactive original SVG Front / Back / Side body measurement diagrams with hover guides.
  - Seamly2D / OpenSloper `.vit`/`.smis` XML measurement import & export.
- **Test Gate:** Pytest suite for auth isolation, unit conversions, sanity warnings, history immutability, `.vit` round-trip, and frontend build/typecheck.

## Phase 3: Garment-Specific Parametric Pattern Drafting Engine & Customization Studio
**Deliverables:**
- `packages/pattern-engine`: Geometry kernel (`Point`, `CubicBezier`, `PatternPiece`, `StitchingSeam`, Shapely seam-allowance offsetter, SVG renderer, `PatternQCValidator`).
- **Batch 3A (Priority 1 — Core Indian Women's Blocks):**
  - Straight-Cut Kurti, A-Line Kurti, Punjabi Suit (Kameez + Simple Salwar), Patiala Salwar, Churidar, Palazzo, Cigarette Pants, Classic 4-Dart Saree Blouse, Princess-Cut Blouse, Anarkali Suit, Pakistani Suit, Ladies' Shirt, Basic Blouse, Lehenga, Skirt, Dupatta.
- **Batch 3B (Priority 2 & 3 — Western & Children's Blocks):**
  - Women's shirt, trousers, jeans, dress, skirt, top, jacket; Men's shirt & trousers; Baby frock, children's dress, shirt, pants, school uniform.
- Design Customization Studio (necklines, sleeve styles/lengths, kurti length, side slits, fit ease, waist shape, darts, pleats, pockets, collars, cuffs, borders, embroidery zones) dynamically regenerating SVG patterns & QC reports.
- Pattern Drafting Studio UI with zoom/pan, seam vs. cut line toggle, grainline/notch inspection, formula traceability drawer, and QC warning banner.
- **Test Gate:** Multi-body-shape test matrix (petite, standard, plus-size, tall, pear/apple/hourglass) validating formula outputs, seam-length matching (`<= 2 mm` delta), sleeve-to-armhole ease bounds, non-self-intersecting polygons, and SVG validity.

## Phase 4: Geometry-Driven Fabric Calculator
**Deliverables:**
- `packages/fabric-engine` fabric requirement calculator reading actual generated `PatternPiece` cutting outlines.
- Supports fabric widths `36"`, `44"`, `54"`, `58"`, `60"` + custom width; fabric types with shrinkage profiles; garment count; nap/one-way print lock; print repeat & matching allowance.
- Outputs Main, Lining, Contrast, Extra allowance, Total metres, Wastage %, and an **explicit itemized Assumptions panel**.
- Fabric Calculator UI integrated directly with Design Customization (live updates on any design change).
- **Test Gate:** Unit tests across all 5 standard fabric widths, napped vs. non-napped fabrics, multi-garment scaling, and edge cases (piece wider than half-fold width automatically switching to open-width or flagging seam join).

## Phase 5: Automatic Fabric Cutting Layout (Marker) Studio
**Deliverables:**
- Grainline- & fold-edge-safe marker placement algorithm (Shapely polygon collision + shelf/skyline packing).
- Interactive Cutting Layout canvas: drag/reposition, grainline-enforced rotation (explicitly blocking illegal rotations on napped/directional fabrics), lock pieces, fold-line visualization, live wastage %, and print preview.
- Optional Nestbolt (MIT) adapter interface for irregular true-shape nesting.
- **Test Gate:** Geometry tests proving zero piece overlap, zero out-of-bounds placement, strict enforcement of `cut_on_fold` and `nap_locked` constraints.

## Phase 6: Visual Stitching Instructions & Tutorial Library
**Deliverables:**
- Structured garment-specific cutting sequences, joining order, seam locations, finishing techniques, and final garment SVG previews across the garment library.
- Original technical SVG illustrations (never decorative stock fillers) + optional vetted educational video links.
- Stitching Tutorial Library UI with step checklists, tools list, time estimates, and common mistakes.
- **Test Gate:** Content completeness checks ensuring every garment in the library has sequenced cutting & stitching steps linked to its actual pattern piece IDs.

## Phase 7: NAVIC Beginner Learning Mode
**Deliverables:**
- Skill-level onboarding (`complete_beginner`, `basic_cutting`, `basic_stitching`, `experienced_tailor`) dynamically adapting jargon tooltips across the entire website.
- Complete 14-lesson NAVIC curriculum (tools, measuring, fabric ID, folding, marking, safe cutting, sewing machine operation, needle/thread selection, straight seams, attaching sleeves, finishing necklines, hems, final inspection) with original SVG diagrams, time estimates, mistakes, and quality checkpoints.
- Progress tracking per learner.
- **Test Gate:** End-to-end learner flow tests and glossary coverage checks.

## Phase 8: AI Virtual Master Tailor (EN / HI / Hinglish)
**Deliverables:**
- Provider-independent LLM orchestration layer (OpenAI-compatible / Anthropic / Gemini / Ollama) + deterministic offline knowledge-base fallback.
- Documented tailoring RAG corpus in English, Hindi, and Hinglish.
- Tool-calling integration bound to verified backend calculation, QC, and fabric endpoints (AI never invents measurements or overrides formulas).
- Context-aware AI Master Tailor page & persistent side drawer available at every workflow stage.
- **Test Gate:** Safety & accuracy tests verifying the AI refuses to fabricate missing measurements, cites verified pattern dimensions, responds properly in EN/HI/Hinglish, and gracefully handles missing API keys.

## Phase 9: 1:1 Scale PDF & Tiled Export Centre
**Deliverables:**
- `packages/pdf-engine` generating all 7 professional PDFs: Measurement Sheet, Pattern Drafting Sheet, Full-Scale Tiled Cutting Pattern (`A4`, `A3`, `A0`), Fabric Requirement Sheet, Cutting Layout, Stitching Instructions, and Final Quality Inspection Checklist.
- True 1:1 scale calibration square (`5 cm × 5 cm` and `2 in × 2 in`), page grid labels, overlap tabs, alignment crosshairs, and seam allowance legends.
- Authenticated PDF Export Centre UI with download history and authorization checks.
- **Test Gate:** Automated PDF scale verification tests parsing generated ReportLab PDF vector coordinates to prove `5 cm == 141.732 pt` within `±0.05 pt` and exact tile boundary continuity.

## Phase 10: Order Management, Business Dashboard, Hardening & Deployment
**Deliverables:**
- Order Management workflow (status pipeline, due dates, linked customer/pattern/fabric/exports) and Tailoring Business Dashboard (KPIs, upcoming deliveries, customer metrics).
- Full Docker Compose production stack (`web`, `api`, `postgres`), backup/restore scripts, CI workflow, security headers, rate limiting, and complete setup/deployment documentation.
- Physical garment toile validation protocol & printable tailor sign-off sheet for promoting patterns from `math_verified` to `toile_verified`.
- **Test Gate:** Full regression suite (unit + geometry + PDF scale + API integration + frontend production build).
