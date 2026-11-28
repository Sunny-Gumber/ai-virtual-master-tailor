<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# NAVIC — Open-Source Virtual Master Tailor

**NAVIC** (*No-Experience Virtual Assistant for Individual Clothing* — AI Virtual Master Tailor) is an **open-source, community-improvable digital tailoring, parametric pattern-making, fabric calculation, and garment-construction education platform** under active phased development.

Our long-term goal is to enable anyone—complete beginners, home-based tailors, fashion students, educators, and boutique tailors—to go from raw body measurements to accurately cut and stitched garments using free, open-source software.

---

## Core Open-Source Principles & Honest Cost Boundaries

- **Free & Open-Source Software (No Software Paywalls):** All core tailoring capabilities (account registration, customer & measurement management, and planned parametric drafting, seam-matching QC, fabric calculations, cutting layouts, stitching guides, NAVIC beginner lessons, and 1:1 printable PDFs) are licensed as free open-source software with **no mandatory subscription, commercial license, or paid AI API requirement**.
- **Software Freedom vs. Hosting & Operating Costs:** Free software does **not** mean unlimited free hosting or unlimited free storage. Operating any public hosted NAVIC instance incurs real server, bandwidth, storage, and backup costs; public community instances may enforce reasonable storage/rate quotas and seek transparent donations or sponsorships to remain sustainable.
- **Self-Hosting Costs (Independent Deployment):** Anyone can self-host NAVIC independently via Docker and PostgreSQL. Typical self-hosting requires your own computer or modest VPS (compute, disk storage, domain/TLS, and backups), with zero software licensing fees.
- **Optional AI & Provider Costs:** All core tailoring calculations are designed to run **100% deterministically and offline without AI**. AI assistance (planned for Phase 8) is strictly optional:
  - *Zero-API-fee options:* built-in deterministic offline knowledge-base assistant, or locally hosted open-weight models via Ollama/llama.cpp (requiring local CPU/RAM/GPU hardware).
  - *Optional external AI providers:* if a user or operator chooses an external API (OpenAI-compatible, Anthropic, Gemini), third-party per-token fees are paid directly to that provider.
- **Public Platform, Private Customer Data:** Open access to the platform and educational library never makes personal customer data public. Authentication, RBAC, per-account (`owner_user_id`) database isolation, and audit logging keep every user's customer measurements private.
- **Physical Verification Standard:** No garment pattern will be marked `toile_verified` until it passes automated geometry/scale CI checks **and** physical muslin/toile garment testing reviewed by a qualified tailor.

---

## Current Implementation Status (Implemented vs. Planned)

| Phase / Track | Current Status | Location |
|---|---|---|
| **Phase 1:** Open-source research, architecture, schema design, risk register | **Implemented on `main`** | `docs/` |
| **Phase 2:** Monorepo scaffold (`apps/web`, `services/api`), PostgreSQL 16 + Alembic migration, Argon2id/JWT auth, RBAC, Customer & Measurement Studio (4-part separation, in/cm, Front/Back/Side SVG diagrams, warnings, history diffs, custom fields, `.vit` XML) | **Implemented — Open for Review in PR #1** *(not yet merged to `main`)* | Branch `feat/phase-2-measurement-studio` |
| **Open-Source Strategy, Licensing & CI:** `AGPL-3.0`/`LGPL-3.0`/`CC-BY-SA-4.0` texts, DCO 1.1, GitHub Actions CI (Gitleaks, license/DCO checks, backend/frontend CI) | **Open for Review in PR #2** *(not yet merged to `main`)* | Branch `docs/navic-open-source-strategy` |
| **Phases 3–5:** Parametric pattern engine, garment library, fabric calculator, grainline-safe cutting layout | **Planned (Not Started)** | Future `packages/pattern-engine/`, `packages/fabric-engine/` |
| **Phases 6–9:** Visual stitching library, NAVIC 14-lesson mode, optional AI / offline assistant, 1:1 tiled PDF engine | **Planned (Not Started)** | Future `packages/knowledge-base/`, `packages/pdf-engine/` |
| **Phase 10:** Production self-hosting Docker package, Order Management, Community Contribution Portal | **Planned (Not Started)** | Future `infra/docker/`, `community/` |

---

## Licensing & Exact Directory Scope

The root [`LICENSE`](LICENSE) file (**GNU AGPL-3.0-or-later**) is the default license for this repository and governs the integrated NAVIC web application. Separately licensed components live in clearly demarcated directories with verbatim SPDX license texts in [`LICENSES/`](LICENSES/) and per-file `SPDX-License-Identifier` headers:

| Scope (Current & Planned Paths) | License (`SPDX-License-Identifier`) | Full Legal Text |
|---|---|---|
| **Main Application, API, CI & Ops:** `apps/**`, `services/**`, `infra/**`, `scripts/**`, `.github/**`, and any unspecified executable code | `AGPL-3.0-or-later` | [`LICENSE`](LICENSE) / [`LICENSES/AGPL-3.0-or-later.txt`](LICENSES/AGPL-3.0-or-later.txt) |
| **Standalone Core Libraries (Planned, Phases 3–9):** `packages/pattern-engine/**`, `packages/fabric-engine/**`, `packages/pdf-engine/**` | `LGPL-3.0-or-later` *(standalone original libraries; see notice in `OPEN_SOURCE_LICENSES.md`)* | [`LICENSES/LGPL-3.0-or-later.txt`](LICENSES/LGPL-3.0-or-later.txt) + companion [`LICENSES/GPL-3.0-or-later.txt`](LICENSES/GPL-3.0-or-later.txt) |
| **Documentation, Educational Content, SVG Diagrams & Translations:** `docs/**`, `README.md`, `CONTENT_LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`, planned `packages/knowledge-base/**`, planned `community/tutorials/**`, planned `community/validations/**` | `CC-BY-SA-4.0` *(strictly separated from AGPL/LGPL executable source code)* | [`CONTENT_LICENSE`](CONTENT_LICENSE) / [`LICENSES/CC-BY-SA-4.0.txt`](LICENSES/CC-BY-SA-4.0.txt) |

Contributions use the **Developer Certificate of Origin (DCO) 1.1** (`git commit -s`). See [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`docs/OPEN_SOURCE_LICENSES.md`](docs/OPEN_SOURCE_LICENSES.md).

---

## Repository Documentation

- [Open-Source Research & Reuse Evaluation](docs/OPEN_SOURCE_RESEARCH.md) — Empirical inspection of Seamly2D, OpenSloper, FreeSewing, GarmentCode, OpenPattern, Patro, and Nestbolt with verified upstream license terms.
- [Technical Architecture & Database Design](docs/ARCHITECTURE.md) — Implemented vs. planned architecture, deterministic offline core, optional local-model AI, self-hosting design, privacy isolation, and community contribution design.
- [Phased Project Plan](docs/PROJECT_PLAN.md) — 10 testable implementation phases and gates.
- [Risk Register](docs/RISK_REGISTER.md) — Tailoring accuracy, geometry, PDF scale, licensing boundaries, public-instance abuse/costs, and community validation risks.
- [Open-Source License Strategy & Inventory](docs/OPEN_SOURCE_LICENSES.md) — Exact scope rules, lockfile-verified dependencies, upstream license analysis, and unresolved legal questions for counsel review.
- [Contributing Guide](CONTRIBUTING.md) — DCO 1.1 process and contribution tracks.
- [Security Policy](SECURITY.md) — Vulnerability disclosure and self-hosting hardening checklist.
