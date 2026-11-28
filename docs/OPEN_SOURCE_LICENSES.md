# Open-Source License Inventory

This file tracks all adopted runtime dependencies and evaluated open-source projects to ensure strict license compatibility across the platform.

## Adopted Core Stack (Permissive Licenses Only)

| Component | Package / Technology | License | Usage |
|---|---|---|---|
| Web Framework | Next.js / React / TypeScript | MIT | Frontend web application (`apps/web`) |
| Styling & Icons | Tailwind CSS / lucide-react | MIT / ISC | Responsive UI & accessible iconography |
| Frontend Validation | Zod | MIT | Client-side form & measurement schema validation |
| API Framework | FastAPI / Starlette / Uvicorn | MIT / BSD-3-Clause | Backend REST API (`services/api`) |
| Data Validation | Pydantic v2 | MIT | Request/response & measurement validation |
| ORM & Migrations | SQLAlchemy 2 / Alembic | MIT | Database models and schema migrations |
| Database | PostgreSQL 16 | PostgreSQL License | Primary relational database |
| Password Hashing | argon2-cffi | MIT | Secure user credential hashing |
| 2D Geometry Engine | Shapely (GEOS) | BSD-3-Clause / LGPL-2.1 (dynamic GEOS) | Seam allowance polygon offsets, intersections, marker collision, area math |
| Numerical & Curve Math | NumPy / SciPy | BSD-3-Clause | Bézier arc-length integration, curve fitting & intersections |
| PDF Generation | ReportLab / PyPDF | BSD-3-Clause | Exact 1:1 true-scale PDFs & A4/A3/A0 tiled pattern sheets |
| Testing | pytest / httpx / Vitest | MIT / BSD | Automated unit, geometry, PDF scale & API tests |

## Evaluated External Tailoring & Nesting Projects

| Project | Repository | License | Status in This Project |
|---|---|---|---|
| Seamly2D | `FashionFreedom/Seamly2D` | GPLv3+ | **Not linked.** Clean XML `.vit`/`.smis` measurement file interchange only. |
| OpenSloper | `opensloper/opensloper` | GPLv3+ | **Not linked.** Architectural reference only (seam-length QC checks, calibration square, problem reporting). |
| FreeSewing | `freesewing/freesewing` | MIT | **Candidate optional adapter** for Priority 2 Western block reference validation. |
| GarmentCode / PyGarment | `maria-korosteleva/GarmentCode` | MIT | **Architectural inspiration** (`Edge`/`Panel`/`StitchingSeam` graph abstraction). |
| Nestbolt | `skulitom/Nestbolt` | MIT | **Candidate optional Phase 5B adapter** for true-shape irregular polygon nesting. |
| OpenPattern | `fmetivier/OpenPattern` | GPLv3 | **Not used** (GPLv3 copyleft & matplotlib-coupled rendering). |
| Patro | `FabriceSalvaire/Patro` | AGPL-3.0 | **Rejected** (strong network copyleft incompatible with web SaaS). |
