<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Open-Source License Strategy, Boundaries & Verified Inventory

> **Disclaimer:** This document records engineering due diligence based on inspecting actual repository `LICENSE` files and dependency metadata. It is **not formal legal advice**; unresolved boundary questions are tracked explicitly in Section 6 for qualified open-source legal counsel review before integrating any third-party copyleft code.

---

## 1. NAVIC 3-Tier Licensing Model & Exact File Scope

The root [`LICENSE`](../LICENSE) (**GNU AGPL-3.0-or-later**) is the default license for this repository and governs the integrated NAVIC web application. Separately licensed components live in explicit directories, use per-file `SPDX-License-Identifier` headers, and include verbatim SPDX legal texts under [`LICENSES/`](../LICENSES/):

| Tier & License | Exact Directory / File Scope | Current Status | Verbatim License Text(s) |
|---|---|---|---|
| **Tier 1: `AGPL-3.0-or-later`** | `apps/**`, `services/**`, `infra/**`, `scripts/**`, `.github/**`, and any unspecified executable code | `.github/**` in PR #2; `apps/`, `services/`, `infra/`, `scripts/` in PR #1 | [`LICENSE`](../LICENSE) & [`LICENSES/AGPL-3.0-or-later.txt`](../LICENSES/AGPL-3.0-or-later.txt) |
| **Tier 2: `LGPL-3.0-or-later`** | Planned standalone original libraries: `packages/pattern-engine/**`, `packages/fabric-engine/**`, `packages/pdf-engine/**` | **Planned (Not Yet Created — Phases 3–9)** | [`LICENSES/LGPL-3.0-or-later.txt`](../LICENSES/LGPL-3.0-or-later.txt) + required companion [`LICENSES/GPL-3.0-or-later.txt`](../LICENSES/GPL-3.0-or-later.txt) (per LGPLv3 §0) |
| **Tier 3: `CC-BY-SA-4.0`** | `docs/**`, `README.md`, `CONTENT_LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`, planned `packages/knowledge-base/**`, planned `community/tutorials/**`, planned `community/validations/**` | `docs/` & root docs live; `packages/knowledge-base/` & `community/` planned (Phases 6–10) | [`CONTENT_LICENSE`](../CONTENT_LICENSE) & [`LICENSES/CC-BY-SA-4.0.txt`](../LICENSES/CC-BY-SA-4.0.txt) |

### Boundary & Mixing Rules
1. **Root `LICENSE` vs. Subdirectories:** The root `LICENSE` (`AGPL-3.0-or-later`) governs the combined web application and any file lacking an overriding notice. Standalone libraries under `packages/{pattern,fabric,pdf}-engine/` will each include a local `LICENSE` / `COPYING.LESSER` notice and per-file `SPDX-License-Identifier: LGPL-3.0-or-later` headers so downstream users can consume those packages independently under LGPL-3.0-or-later.
2. **LGPL-3.0-or-later Standalone Library Purity:** Any code added to `packages/{pattern,fabric,pdf}-engine/` must remain original or use only permissive / LGPL-compatible dependencies (`MIT`, `BSD`, `Apache-2.0`, `ISC`, `LGPL-3.0-or-later`). **Do NOT copy `GPL-3.0` or `AGPL-3.0` upstream code into an `LGPL-3.0-or-later` standalone package** without upgrading that package's license accordingly.
3. **CC-BY-SA-4.0 Data Separation:** CC BY-SA 4.0 is one-way compatible with GPLv3 and is **not** automatically two-way compatible with AGPL-3.0. Educational text, tutorials, and SVG assets under `CC-BY-SA-4.0` must stay strictly separated as content/data files and never be embedded directly inside AGPL-3.0 or LGPL-3.0 source code.
4. **Contributor Licensing:** All contributions use the **Developer Certificate of Origin (DCO) 1.1** (`Signed-off-by:` via `git commit -s`), verified automatically in GitHub Actions.

---

## 2. Third-Party Dependency Compatibility Policy

- **Permitted in `AGPL-3.0-or-later` Integrated App:** `MIT`, `MIT-0`, `BSD-2-Clause`, `BSD-3-Clause`, `0BSD`, `Apache-2.0`, `ISC`, `PSF-2.0` / `PSFL`, `PostgreSQL`, `Unlicense`, `CC0-1.0`, `Zlib`, `LGPL-2.1`, `LGPL-3.0`, `MPL-2.0`, `GPL-3.0-or-later`, `AGPL-3.0-or-later` (and `GPL-3.0-only` / `AGPL-3.0-only` only under v3 terms — see Section 6).
- **Prohibited Across Repository:** `GPL-2.0-only` (incompatible with GPLv3/AGPLv3), proprietary/closed SDKs, mandatory paid-only APIs for core features, and non-OSI source-available licenses (`SSPL`, `BSL` / `BUSL`, `Elastic License v2`, `Commons Clause`).

---

## 3. Verified Frontend Dependencies (Locked in PR #1 `apps/web/package-lock.json`)

Every version and license below was verified directly against `feat/phase-2-measurement-studio:apps/web/package-lock.json` (not yet merged to `main`):

### Direct Dependencies (`apps/web/package.json` → `package-lock.json`)
| Package | Declared Range | Locked Version | Verified License | Scope |
|---|---|---|---|---|
| `next` | `^15.1.6` | `15.5.29` | `MIT` | Runtime |
| `react` | `^19.0.0` | `19.3.1` | `MIT` | Runtime |
| `react-dom` | `^19.0.0` | `19.3.1` | `MIT` | Runtime |
| `lucide-react` | `^0.460.0` | `0.460.0` | `ISC` | Runtime |
| `zod` | `^3.24.1` | `3.25.76` | `MIT` | Runtime |
| `tailwindcss` | `^3.4.17` | `3.4.19` | `MIT` | Build / Dev |
| `postcss` | `^8.4.49` | `8.5.34` | `MIT` | Build / Dev |
| `autoprefixer` | `^10.4.20` | `10.7.1` | `MIT` | Build / Dev |
| `typescript` | `^5.7.2` | `5.9.3` | `Apache-2.0` | Dev |
| `vitest` | `^2.1.8` | `2.1.9` | `MIT` | Dev |
| `@types/node` | `^22.10.2` | `22.20.7` | `MIT` | Dev |
| `@types/react` | `^19.0.6` | `19.3.3` | `MIT` | Dev |
| `@types/react-dom` | `^19.0.2` | `19.3.0` | `MIT` | Dev |

### Full Transitive Audit (`apps/web/package-lock.json` — 223 Total Packages)
- `176` `MIT`, `20` `Apache-2.0`, `10` `LGPL-3.0-or-later` (`@img/sharp-libvips-*` optional native binaries via Next.js), `10` `ISC`, `3` `Apache-2.0 AND LGPL-3.0-or-later` (`@img/sharp-win32-*`), `1` `Apache-2.0 AND LGPL-3.0-or-later AND MIT` (`@img/sharp-wasm32`), `1` `CC-BY-4.0`, `1` `BSD-3-Clause`, `1` `0BSD`.
- **0 prohibited, 0 GPL-2.0-only, 0 proprietary, 0 missing licenses.**

---

## 4. Verified Backend Dependencies (Declared in PR #1 `services/api/pyproject.toml`)

> **Lockfile Transparency Note:** `services/api/pyproject.toml` in PR #1 currently declares **bounded version ranges** rather than a committed Python lockfile. The "Observed Local Venv Version" column records exact versions observed via `importlib.metadata` during local PR #1 testing; committing a reproducible Python lockfile (`requirements.lock` / `uv.lock`) is a tracked follow-up item after PR #1 merges.

| Package | Declared Range (`pyproject.toml`) | Observed Local Venv Version | Verified Package Metadata License | Scope |
|---|---|---|---|---|
| `fastapi` | `>=0.115.0,<1.0.0` | `0.165.0` | `MIT` | Runtime |
| `uvicorn[standard]` | `>=0.30.0,<1.0.0` | `0.55.0` | `BSD-3-Clause` | Runtime |
| `sqlalchemy` | `>=2.0.35,<3.0.0` | `2.1.9` | `MIT` | Runtime |
| `alembic` | `>=1.13.3,<2.0.0` | `1.20.1` | `MIT` | Runtime |
| `psycopg[binary]` | `>=3.2.0,<4.0.0` | `3.3.9` | `LGPL-3.0-only` | Runtime |
| `pydantic` | `>=2.9.0,<3.0.0` | `2.14.4` | `MIT` | Runtime |
| `pydantic-settings` | `>=2.5.0,<3.0.0` | `2.16.3` | `MIT` | Runtime |
| `email-validator` | `>=2.2.0,<3.0.0` | `2.4.0` | `Unlicense` | Runtime |
| `PyJWT` | `>=2.9.0,<3.0.0` | `2.15.1` | `MIT` | Runtime |
| `argon2-cffi` | `>=23.1.0,<25.0.0` | `23.1.0` | `MIT` | Runtime |
| `defusedxml` | `>=0.7.1,<1.0.0` | `0.7.1` | `PSFL` | Runtime |
| `python-multipart` | `>=0.0.12,<1.0.0` | `0.0.34` | `Apache-2.0` | Runtime |
| `pytest` | `>=8.3.0,<9.0.0` | `8.4.2` | `MIT` | Dev |
| `httpx` | `>=0.27.0,<1.0.0` | `0.29.0` | `BSD-3-Clause` | Dev |
| `ruff` | `>=0.7.0,<1.0.0` | `0.17.6` | `MIT` | Dev |

All 46 observed direct + transitive Python packages (including `starlette` BSD-3-Clause, `certifi` MPL-2.0, `opentelemetry-api` Apache-2.0, `cffi` MIT-0, `dnspython` ISC) were checked with zero prohibited licenses.

### Planned Future Dependencies (Not Yet Installed — Phases 3–10)
- `PostgreSQL 16` (`PostgreSQL License`) — installed locally & in CI service container
- `Shapely` (`BSD-3-Clause`; dynamic `GEOS` `LGPL-2.1-or-later`), `NumPy` / `SciPy` (`BSD-3-Clause`) — Planned Phase 3
- `ReportLab` / `PyPDF` (`BSD-3-Clause`) — Planned Phase 9
- `Ollama` / `llama.cpp` (`MIT`) — Planned Phase 8 (optional local AI runtime)

---

## 5. Inspected External Tailoring & Nesting Projects (Actual Upstream `LICENSE` Files Checked)

| Project | Repository | Actual Inspected Upstream License | Compatibility Notes | Planned Usage in NAVIC |
|---|---|---|---|---|
| **Seamly2D** | `FashionFreedom/Seamly2D` | `LICENSE`: GNU GPL v3 (`GPL-3.0-or-later` per project README/headers) | Compatible with `AGPL-3.0-or-later` combined app (GPLv3 §13); **not** embeddable in `LGPL-3.0-or-later` standalone packages. | `.vit`/`.smis` XML file interchange only (implemented in PR #1); no code linked. |
| **OpenSloper** | `opensloper/opensloper` | `LICENSE`: GNU GPL v3 (`GPLv3 or later` per README) | Compatible with `AGPL-3.0-or-later` combined app (GPLv3 §13); **not** embeddable in `LGPL-3.0-or-later` standalone packages. | Architectural reference only; no code linked. |
| **FreeSewing** | `freesewing/freesewing` | `LICENSE`: `MIT` | Compatible with both `AGPL-3.0-or-later` and `LGPL-3.0-or-later`. | Candidate optional Phase 3B reference/adapter for Priority 2 Western blocks. |
| **GarmentCode** | `maria-korosteleva/GarmentCode` | `LICENSE`: `MIT` | Compatible with both `AGPL-3.0-or-later` and `LGPL-3.0-or-later`. | Architectural inspiration for Phase 3 seam-graph model. |
| **OpenPattern** | `fmetivier/OpenPattern` | `LICENSE`: GNU GPL v3 (`setup.py` reads `LICENSE`; no explicit `or later` clause — treat conservatively as `GPL-3.0-only` unless per-file headers verify otherwise) | Compatible with `AGPL-3.0` (v3 §13) only under v3 terms; **cannot** be copied into `LGPL-3.0-or-later` standalone packages. | Published stylists' drafting methods referenced via books; do not copy code directly without per-file license check. |
| **Patro** | `FabriceSalvaire/Patro` | `LICENSE-AGPL-3.0.md`: GNU AGPL v3 (README states `AGPLv3` — treat conservatively as `AGPL-3.0-only` unless per-file headers verify otherwise) | Compatible with `AGPL-3.0` app under v3 terms; **cannot** be copied into `LGPL-3.0-or-later` standalone packages. | Not used (Shapely + NumPy/SciPy preferred). |
| **Nestbolt** | `skulitom/Nestbolt` | `LICENSE`: `MIT` | Compatible with both `AGPL-3.0-or-later` and `LGPL-3.0-or-later`. | Candidate optional Phase 5B irregular nesting adapter. |

---

## 6. Unresolved Legal Questions & Counsel Review Items

Before shipping public binary distributions or incorporating any external copyleft source code, the following items warrant review by open-source legal counsel:

1. **`LGPL-3.0-only` (`psycopg` / `psycopg-binary`) vs. `AGPL-3.0-or-later`:** `psycopg-binary` distributes prebuilt wheels containing `libpq` (PostgreSQL License) and `OpenSSL` (Apache-2.0) under `LGPL-3.0-only`. While `LGPL-3.0-only` is widely used in AGPL-3.0 Python web apps (and dynamic linking preserves LGPLv3 compliance), counsel should confirm whether `psycopg` source builds (or pure BSD `pg8000`) are preferable if NAVIC ever distributes prebuilt container images under `AGPL-3.0-or-later` (note: `only` vs `or-later` matters if a future AGPLv4 is ever chosen).
2. **`OpenPattern` / `Patro` `only` vs. `or-later`:** Because neither repo's top-level license notice explicitly states `"or any later version"`, NAVIC must NOT copy source code from either repo without per-file header inspection and legal confirmation of v3-only constraints.
3. **CC BY-SA 4.0 SVG Diagrams Rendered Inside an AGPL-3.0 Web UI:** Confirm that serving `CC-BY-SA-4.0` SVG/Markdown educational assets as static content or API data payloads rendered by the AGPL-3.0 web client constitutes clean aggregation (preserving distinct licenses with clear attribution) rather than a single combined work triggering license conflict.
4. **DCO vs. Inbound License Clarity for Multi-License PRs:** Confirm whether the DCO 1.1 workflow + per-file `SPDX-License-Identifier` headers are sufficient for multi-licensed contributions (`AGPL-3.0-or-later`, `LGPL-3.0-or-later`, `CC-BY-SA-4.0`) across international contributors.
