# AI Virtual Master Tailor

An AI-powered tailoring, parametric pattern-making, fabric calculation, cutting layout, and beginner stitching education platform—built to guide everyone from complete beginners (**NAVIC Mode**) to professional Indian and Western master tailors from raw body measurements to a professionally finished garment.

> **Engineering & Tailoring Accuracy Standard**
> Every garment formula in this repository is traceable to a documented drafting method, versioned, and covered by automated unit, geometry, and 1:1 PDF scale tests. No pattern is marked `production_verified` until it passes automated seam-matching & geometry checks **and** physical toile/muslin garment testing reviewed by a professional master tailor.

## Repository Documentation (Phase 1)

- [Open-Source Research & Reuse Evaluation](docs/OPEN_SOURCE_RESEARCH.md) — Empirical inspection of Seamly2D, OpenSloper, FreeSewing, GarmentCode, OpenPattern, Patro, and Nestbolt.
- [Technical Architecture & Database Design](docs/ARCHITECTURE.md) — Full-stack architecture, parametric drafting engine design, 17-entity relational schema, AI tool-calling/RAG design, and security model.
- [Phased Project Plan](docs/PROJECT_PLAN.md) — 10 testable implementation phases with acceptance criteria and test gates.
- [Risk Register](docs/RISK_REGISTER.md) — Tailoring accuracy, licensing, PDF calibration, nesting, AI hallucination, and data privacy risks with mitigations.
- [Open-Source License Inventory](docs/OPEN_SOURCE_LICENSES.md) — Tracked licenses for all adopted and evaluated open-source dependencies.

## Planned Monorepo Structure

```text
ai-virtual-master-tailor/
├── apps/
│   └── web/                  # Next.js (App Router, TypeScript, Tailwind CSS)
├── services/
│   └── api/                  # FastAPI backend, auth, RBAC, PostgreSQL/Alembic, AI orchestration
├── packages/
│   ├── pattern-engine/       # Standalone Python parametric drafting, geometry, QC & SVG engine
│   ├── fabric-engine/        # Fabric requirement calculator & grainline-safe cutting layout marker
│   ├── pdf-engine/           # 1:1 true-scale PDF & tiled A4/A3/A0 generator with calibration square
│   └── knowledge-base/       # Documented drafting methods, NAVIC lessons & EN/HI/Hinglish RAG corpus
├── infra/
│   └── docker/               # Docker Compose (Postgres, API, Web), backup scripts
└── docs/                     # Architecture, research, drafting references & validation logs
```

## Status

- **Phase 1 (Research & Technical Architecture):** Completed — pending architecture review before Phase 2 implementation.
- **Next Up — Phase 2:** Core Platform Skeleton, Auth/RBAC, Database Migrations, Customer & Measurement Management Studio (cm/in, validation warnings, history, custom fields, Seamly2D `.vit`/`.smis` import/export).
