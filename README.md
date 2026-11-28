# NAVIC — Open-Source Virtual Master Tailor

**NAVIC** (*No-Experience Virtual Assistant for Individual Clothing* — AI Virtual Master Tailor) is a **genuinely open-source, free, and publicly accessible** digital tailoring, parametric pattern-making, fabric calculation, and garment-construction education platform.

Our mission is to empower anyone in the world—complete beginners, home-based tailors, fashion students, community educators, and boutique master tailors—to go from raw body measurements to accurately cut and professionally stitched garments with **zero paywalls and zero proprietary lock-in**.

> **Core Public & Open-Source Guarantees**
> - **Free & Publicly Accessible:** Anyone can access the public NAVIC platform, create an account, and use all core tailoring features with **no mandatory subscription, commercial license, or paid AI API key**.
> - **Offline & Deterministic Core:** Measurement conversions, consistency warnings, parametric pattern drafting, seam-matching QC, fabric requirement math, grainline-safe cutting layouts, 1:1 tiled PDFs, and structured stitching instructions all run **100% deterministically with zero external LLM or cloud dependency**.
> - **Optional, Configurable AI (Local Models Supported):** AI tutoring is strictly optional and works with locally hosted open-weight models (e.g., Ollama, llama.cpp, vLLM) or user-configured providers, with a built-in deterministic offline knowledge-base assistant as default.
> - **Public Platform, Private Customer Data:** Open access to the platform and educational library **never** makes customer measurements or personal information public. Strict per-account data isolation, Argon2id authentication, RBAC, and audit logging protect every user's customers.
> - **Independent Self-Hosting:** Anyone—from a home tailor to a sewing school or NGO—can self-host NAVIC independently via documented Docker Compose deployment.
> - **Community-Contributable & Verifiable Tailoring Accuracy:** Garment templates, documented drafting formulas, peer pattern reviews, physical toile/muslin validations, tutorials, SVG diagrams, and translations are open to community contributions. No pattern is marked `toile_verified` until it passes automated geometry/scale CI checks **and** physical garment review by a qualified tailor.

## Licensing

NAVIC uses a transparent 3-tier open-source licensing model designed to keep the platform and its educational knowledge permanently open:

| Scope | License | Purpose |
|---|---|---|
| **Main Web Application** (`apps/web`, `services/api`, integrated platform) | **GNU AGPL-3.0-or-later** ([`LICENSE`](LICENSE)) | Ensures public/hosted improvements to NAVIC remain open-source for the global tailoring community and stays legally compatible with GPLv3+/AGPL-3.0 pattern CAD ecosystems. |
| **Standalone Core Libraries** (`packages/pattern-engine`, `packages/fabric-engine`, `packages/pdf-engine`) | **GNU LGPL-3.0-or-later** *(or AGPL-3.0/GPLv3+ if incorporating GPLv3/AGPL-3.0 upstream code)* | Encourages reuse across open-source fashion & CAD projects while keeping engine improvements open. |
| **Educational Content, Tutorials, SVG Diagrams, Drafting Docs & Translations** (`packages/knowledge-base`, `docs/`) | **CC BY-SA 4.0** ([`CONTENT_LICENSE`](CONTENT_LICENSE)) | Allows educators, students, and tailors worldwide to freely share, print, translate, and improve tailoring lessons under attribution & share-alike terms. |

See [docs/OPEN_SOURCE_LICENSES.md](docs/OPEN_SOURCE_LICENSES.md) for the complete compatibility policy and verified dependency inventory.

## Repository Documentation

- [Open-Source Research & Reuse Evaluation](docs/OPEN_SOURCE_RESEARCH.md) — Empirical inspection of Seamly2D, OpenSloper, FreeSewing, GarmentCode, OpenPattern, Patro, and Nestbolt under AGPL-3.0 compatibility.
- [Technical Architecture & Database Design](docs/ARCHITECTURE.md) — Offline-first deterministic engines, optional local-model AI, self-hosting Docker architecture, strict per-user privacy isolation, and community contribution design.
- [Phased Project Plan](docs/PROJECT_PLAN.md) — 10 testable implementation phases with acceptance criteria, community gates, and automated test suites.
- [Risk Register](docs/RISK_REGISTER.md) — Tailoring accuracy, geometry, PDF scale, license compliance, public-instance privacy/abuse, community formula quality, and vendor-independence mitigations.
- [Open-Source License Inventory](docs/OPEN_SOURCE_LICENSES.md) — Licensing model, compatibility matrix, and verified dependency list.
- [Contributing Guide](CONTRIBUTING.md) — How to contribute code, garment drafting templates, physical toile reviews, tutorials, SVG illustrations, and translations.
- [Security Policy](SECURITY.md) — Responsible disclosure and self-hosting security checklist.

## Planned Monorepo Structure

```text
ai-virtual-master-tailor/
├── apps/
│   └── web/                  # Next.js (App Router, TypeScript, Tailwind CSS) — AGPL-3.0-or-later
├── services/
│   └── api/                  # FastAPI backend, auth, RBAC, PostgreSQL/Alembic, optional AI — AGPL-3.0-or-later
├── packages/
│   ├── pattern-engine/       # Deterministic Python parametric drafting, geometry, QC & SVG — LGPL-3.0-or-later
│   ├── fabric-engine/        # Deterministic fabric calculator & grainline-safe marker — LGPL-3.0-or-later
│   ├── pdf-engine/           # 1:1 true-scale PDF & tiled A4/A3/A0 generator — LGPL-3.0-or-later
│   └── knowledge-base/       # Community drafting docs, NAVIC lessons, SVG guides & locales — CC BY-SA 4.0
├── community/                # Community garment templates, toile validation logs & translations — CC BY-SA 4.0 / LGPL-3.0
├── infra/
│   └── docker/               # Self-hosting Docker Compose (PostgreSQL, API, Web, optional Ollama) & backup scripts
└── docs/                     # Architecture, research, drafting methods & validation protocols — CC BY-SA 4.0
```

## Project Status

- **Phase 1 (Research & Technical Architecture):** Completed (`main`).
- **Phase 2 (Monorepo Foundation, PostgreSQL/Alembic, Auth/RBAC, Customer & Measurement Studio):** Open for review in **PR #1** (`feat/phase-2-measurement-studio`).
- **Open-Source Strategy & Licensing Update:** Open for review in **PR #2** (`docs/navic-open-source-strategy`).
- **Phase 3 (Garment-Specific Parametric Pattern Drafting Engine):** Held until open-source architecture, licensing, and Phase 2 reviews are complete.
