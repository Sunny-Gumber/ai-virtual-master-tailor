# Open-Source License Strategy & Inventory

NAVIC is a genuinely open-source, publicly accessible Virtual Master Tailor platform. This document defines NAVIC's licensing model, third-party license compatibility rules, and the verified inventory of dependencies and evaluated open-source tailoring projects.

---

## 1. NAVIC Licensing Model (3-Tier Structure)

| Component Scope | License | Rationale |
|---|---|---|
| **Main Web Application** (`apps/web`, `services/api`, integrated platform) | **GNU AGPL-3.0-or-later** ([`LICENSE`](../LICENSE)) | Guarantees that public and hosted modifications of NAVIC stay open-source for the global tailoring community and ensures legal compatibility with GPLv3+ and AGPL-3.0 tailoring projects. |
| **Standalone Core Libraries** (`packages/pattern-engine`, `packages/fabric-engine`, `packages/pdf-engine`) | **GNU LGPL-3.0-or-later** *(unless a module incorporates GPLv3+/AGPL-3.0 code, in which case that module uses GPLv3+/AGPL-3.0)* | Enables other open-source pattern, CAD, and academic projects to reuse NAVIC's deterministic engines while keeping library improvements open. |
| **Educational Content, Tutorials, SVG Diagrams, Drafting Docs & Translations** (`packages/knowledge-base`, `docs/`, `community/tutorials/`) | **CC BY-SA 4.0** ([`CONTENT_LICENSE`](../CONTENT_LICENSE)) | Standard open educational resource (OER) license permitting worldwide copying, printing, translating, and sharing with attribution and share-alike protection. |

---

## 2. Third-Party Dependency License Compatibility Policy

Under **AGPL-3.0-or-later** (main application) and **LGPL-3.0-or-later** (standalone libraries):

- **Permitted (Compatible OSI Open-Source Licenses):**
  - Permissive: `MIT`, `BSD-2-Clause`, `BSD-3-Clause`, `Apache-2.0`, `ISC`, `PSF-2.0` / `PSFL`, `PostgreSQL`, `Unlicense`, `CC0-1.0`, `MIT-0`, `Zlib`
  - Weak Copyleft: `LGPL-2.1`, `LGPL-3.0`, `MPL-2.0`
  - Strong Copyleft (compatible with the AGPL-3.0 integrated web app via GPLv3 §13): `GPL-3.0-or-later`, `AGPL-3.0-or-later`
  - Educational Content: `CC BY-SA 4.0`, `CC BY 4.0`, `CC0-1.0`
- **Prohibited (Incompatible or Non-Free):**
  - `GPL-2.0-only` (incompatible with GPLv3 / AGPL-3.0)
  - Proprietary / closed-source SDKs or mandatory paid API dependencies
  - Non-OSI source-available licenses (`SSPL`, `BSL`, `Elastic License v2`, `Commons Clause`)

---

## 3. Verified Phase 2 Runtime & Development Dependencies

*(Audited programmatically via `scripts/verify_licenses.py` in PR #1 — 46 Python packages and 13 direct npm packages verified with zero proprietary or incompatible licenses.)*

### Backend (`services/api`)
| Package | Verified Version | License | Compatibility | Role |
|---|---|---|---|---|
| `fastapi` | 0.165.0 | MIT | Compatible | REST API framework |
| `starlette` | 1.10.0 | BSD-3-Clause | Compatible | ASGI web core |
| `uvicorn` | 0.55.0 | BSD-3-Clause | Compatible | ASGI server |
| `SQLAlchemy` | 2.1.9 | MIT | Compatible | Relational ORM |
| `alembic` | 1.20.1 | MIT | Compatible | Schema migrations |
| `psycopg` / `psycopg-binary` | 3.3.9 | LGPL-3.0-only | Compatible | PostgreSQL 16 driver |
| `pydantic` / `pydantic-settings` | 2.14.4 / 2.16.3 | MIT | Compatible | Validation & config |
| `email-validator` | 2.4.0 | Unlicense | Compatible | Email validation |
| `PyJWT` | 2.15.1 | MIT | Compatible | JWT access/refresh tokens |
| `argon2-cffi` | 23.1.0 | MIT | Compatible | Argon2id password hashing |
| `defusedxml` | 0.7.1 | PSFL | Compatible | XXE-safe `.vit` XML import |
| `python-multipart` | 0.0.34 | Apache-2.0 | Compatible | Multipart form handling |
| `pytest` / `httpx` / `ruff` | 8.4.2 / 0.29.0 / 0.17.6 | MIT / BSD-3-Clause | Compatible | Testing & linting |

### Frontend (`apps/web`)
| Package | Verified Version | License | Compatibility | Role |
|---|---|---|---|---|
| `next` | 15.5.29 | MIT | Compatible | React App Router web framework |
| `react` / `react-dom` | 19.3.1 | MIT | Compatible | UI rendering |
| `tailwindcss` / `postcss` / `autoprefixer` | 3.4.19 / 8.5.34 / 10.7.1 | MIT | Compatible | Mobile-first responsive styling |
| `lucide-react` | 0.460.0 | ISC | Compatible | Accessible iconography |
| `zod` | 3.25.76 | MIT | Compatible | Client schema validation |
| `typescript` | 5.9.3 | Apache-2.0 | Compatible | Static type checking |
| `vitest` | 2.1.9 | MIT | Compatible | Frontend unit tests |

### Self-Hosted Infrastructure & Planned Deterministic Engines
| Component | License | Compatibility | Role |
|---|---|---|---|
| PostgreSQL 16 | PostgreSQL License | Compatible | Primary relational database |
| Shapely / GEOS (Phase 3+) | BSD-3-Clause / LGPL-2.1 | Compatible | 2D seam-allowance offsetting & marker geometry |
| NumPy / SciPy (Phase 3+) | BSD-3-Clause | Compatible | Bézier & arc-length calculations |
| ReportLab / PyPDF (Phase 9) | BSD-3-Clause | Compatible | 1:1 true-scale PDF & A4/A3/A0 tiling |
| Ollama / llama.cpp (Phase 8, Optional) | MIT | Compatible | Free local open-weight LLM hosting |

---

## 4. Evaluated External Tailoring & Nesting Projects

All seven inspected tailoring/nesting projects are **legally compatible with NAVIC under AGPL-3.0-or-later**:

| Project | Repository | License | AGPL-3.0 Compatibility | Status in NAVIC |
|---|---|---|---|---|
| **Seamly2D** | `FashionFreedom/Seamly2D` | GPLv3+ | Compatible | `.vit`/`.smis` XML measurement interchange implemented; optional headless CLI bridge legally permissible. |
| **OpenSloper** | `opensloper/opensloper` | GPLv3+ | Compatible | Architectural reference (seam-length QC, calibration square); optional interoperability bridge permissible. |
| **FreeSewing** | `freesewing/freesewing` | MIT | Compatible | Candidate optional Phase 3B adapter/reference for Priority 2 Western blocks. |
| **GarmentCode / PyGarment** | `maria-korosteleva/GarmentCode` | MIT | Compatible | Architectural inspiration for `Edge`/`Panel`/`StitchingSeam` graphs. |
| **OpenPattern** | `fmetivier/OpenPattern` | GPLv3 | Compatible | Legally compatible Western formula reference (Gilewska, Chiappetta, Donnano); SVG/ReportLab used instead of `matplotlib`. |
| **Patro** | `FabriceSalvaire/Patro` | AGPL-3.0 | Compatible | Compatible reference; Shapely + NumPy/SciPy preferred on technical maintenance merits. |
| **Nestbolt** | `skulitom/Nestbolt` | MIT | Compatible | Candidate optional Phase 5B irregular true-shape nesting adapter. |
