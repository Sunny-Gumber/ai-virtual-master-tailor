<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Open-Source Research & Reusable Components Evaluation

Before designing custom pattern-drafting or nesting engines, we directly inspected the source repositories, `LICENSE` files, architectures, and capabilities of seven open-source tailoring CAD and 2D nesting projects.

Because **NAVIC** uses a 3-tier open-source model—**`AGPL-3.0-or-later`** for the integrated web application, **`LGPL-3.0-or-later`** for planned standalone core libraries (`packages/{pattern,fabric,pdf}-engine`), and **`CC-BY-SA-4.0`** for educational content—compatibility depends on **which NAVIC tier** interacts with an upstream project and on each upstream project's **actual license terms** (`or-later` vs. `only`).

---

## 1. Inspected Pattern-Making & Nesting Repositories (Actual `LICENSE` Files Verified)

| Project | Repository | Primary Language | Inspected Upstream License | Compatibility Boundary | Key Capabilities | Technical Limitations for NAVIC | Reuse / Integration Decision |
|---|---|---|---|---|---|---|---|
| **Seamly2D** | `FashionFreedom/Seamly2D` | C++ / Qt | `GPL-3.0-or-later` (`LICENSE`: GPLv3; README/headers: GPLv3+) | Compatible with `AGPL-3.0` combined app (GPLv3 §13); **not** embeddable in `LGPL-3.0-or-later` standalone packages. | Mature desktop parametric CAD, individual (`.vit`/`.smis`) and multi-size XML files, seam allowances, notches, grainlines, tiled PDF export, CLI batch mode. | Heavy C++/Qt desktop runtime; no web-native Python API; zero built-in Indian ladies' garment blocks. | **Interoperate via `.vit`/`.smis` XML measurement import/export** (implemented in Phase 2 PR #1). No Seamly2D code linked. |
| **OpenSloper** | `opensloper/opensloper` | Lazarus / Free Pascal | `GPL-3.0-or-later` (`LICENSE`: GPLv3; README: *"GPLv3 or later"*) | Compatible with `AGPL-3.0` combined app (GPLv3 §13); **not** embeddable in `LGPL-3.0-or-later` standalone packages. | Formula dependency graph, seam-length checks, Problems QC tab, Garment sewn preview, `opensloper-cli` JSON-RPC 2.0 + Python client + MCP server, Seamly2D import, tiled PDF with calibration square, WASM web beta. | Niche Lazarus 4.8 / Free Pascal native toolchain for self-hosters; early beta (*"File formats may still change between releases"*); zero Indian blocks. | **Architectural reference only** (seam-length checks, Problems QC panel, 100% calibration square). Avoid mandatory Pascal build dependency; no OpenSloper code linked. |
| **FreeSewing** | `freesewing/freesewing` (moved to Codeberg) | JavaScript / TypeScript | `MIT` (`LICENSE` verified) | Compatible with both `AGPL-3.0-or-later` and `LGPL-3.0-or-later`. | Mature MIT parametric SVG pattern library (`@freesewing/core`) with 60+ Western blocks, seam allowances, notches, grainlines, and SVG output. | JavaScript/Node ecosystem rather than Python; zero Indian ladies' garment blocks (Priority 1). | **Candidate optional Phase 3B adapter/reference** for Priority 2 Western blocks where verified. |
| **GarmentCode / PyGarment** | `maria-korosteleva/GarmentCode` | Python | `MIT` (`LICENSE` verified) | Compatible with both `AGPL-3.0-or-later` and `LGPL-3.0-or-later`. | Clean Python parametric sewing abstractions (`Edge`, `Panel`, `Component`, `Interface`, stitching topology) with JSON/SVG export and Western programs. | Built for 3D cloth simulation datasets rather than tailor-ready cutting sheets—lacks production seam allowance mitering, tailor notches, grainlines, fold annotations, and 1:1 tiled PDFs; no Indian garments. | **Architectural inspiration** for Phase 3's `Edge` → `PatternPiece` → `StitchingSeam` graph model. |
| **OpenPattern** | `fmetivier/OpenPattern` | Python | `GPL-3.0` (`LICENSE`: GPLv3; `setup.py` reads `LICENSE` without explicit `or later` — treat conservatively as `GPL-3.0-only`) | Compatible with `AGPL-3.0` under v3 terms only; **cannot** be copied into `LGPL-3.0-or-later` standalone packages. | Python 1:1 bespoke drafting with A4 tiling via `matplotlib`/`numpy`/`scipy`; implements Gilewska, Chiappetta, and Donnano Western blocks. | Geometry coupled to `matplotlib` rather than structured CAD SVG; Western-only blocks; low activity. | **Do not copy code into standalone libraries.** Cite the underlying published drafting books directly and draft clean SVG + ReportLab PDFs in Phase 3. |
| **Patro** | `FabriceSalvaire/Patro` | Python | `AGPL-3.0` (`LICENSE-AGPL-3.0.md`: AGPLv3; README: `AGPLv3` — treat conservatively as `AGPL-3.0-only`) | Compatible with `AGPL-3.0` app under v3 terms; **cannot** be copied into `LGPL-3.0-or-later` standalone packages. | Python pattern drafting geometry library. | Low recent activity; smaller ecosystem than Shapely + NumPy/SciPy. | **Not used** on technical maintenance grounds (Shapely + NumPy/SciPy preferred). |
| **Nestbolt** | `skulitom/Nestbolt` | Rust / WASM (`jagua-rs` / `sparrow`) | `MIT` (`LICENSE` verified) | Compatible with both `AGPL-3.0-or-later` and `LGPL-3.0-or-later`. | High-efficiency true-shape 2D polygon nesting for fixed sheets (SVG/DXF, rotation constraints, multi-sheet, CLI + browser WASM). | Fixed-sheet model; garment cutting also requires fold-edge locking, nap/one-way print locking, and continuous fabric-bolt length optimization. | **Candidate optional Phase 5B adapter** alongside our planned deterministic grainline/fold/nap-safe Python/Shapely marker placer. |

---

## 2. Core Free & Open-Source Stack (Implemented vs. Planned)

We avoid proprietary SDKs and mandatory paid cloud dependencies; every core feature runs deterministically with free open-source software:

### Implemented in Phase 2 (Open for Review in PR #1)
- **FastAPI + Pydantic v2 + SQLAlchemy 2 + Alembic** (`MIT`), **Uvicorn** (`BSD-3-Clause`), **PyJWT** (`MIT`), **argon2-cffi** (`MIT`), **defusedxml** (`PSFL`), **psycopg** (`LGPL-3.0-only`).
- **Next.js 15 + React 19 + TypeScript + Tailwind CSS + Zod** (`MIT` / `Apache-2.0`), **lucide-react** (`ISC`), **Vitest** (`MIT`).
- **PostgreSQL 16** (`PostgreSQL License`).

### Planned for Phases 3–10 (Not Yet Installed or Implemented)
- **Shapely 2.x** (`BSD-3-Clause` / dynamic GEOS `LGPL-2.1-or-later`) — Exact 2D polygon offsetting for seam allowances, marker collision checks, and fabric area calculations.
- **NumPy & SciPy** (`BSD-3-Clause`) — Cubic Bézier sampling and exact arc-length integration (armhole vs. sleeve-cap matching).
- **ReportLab + PyPDF** (`BSD-3-Clause`) — Exact 1:1 PostScript-point vector PDFs and A4/A3/A0 tiling with calibration squares.
- **Optional Local AI — Ollama / llama.cpp** (`MIT`) — Optional local open-weight LLM runtime (zero API fees; requires local hardware), complementing a zero-cost deterministic offline knowledge-base assistant.

---

## 3. Strategic Conclusion

- **Why a dedicated Python Parametric Pattern Engine is planned for Phase 3:** No inspected open-source CAD library provides documented, unit-tested **Indian ladies' garment drafting** (Punjabi suit, straight/A-line/Anarkali/Pakistani kurtis, Patiala/churidar/simple salwar, palazzo, cigarette pants, saree & princess-cut blouses, lehenga) with web-native SVG, grainline-safe cutting layouts, and 1:1 tiled PDFs.
- **Respecting license boundaries:** Keeping our planned `packages/{pattern,fabric,pdf}-engine` libraries cleanly original on permissive/LGPL dependencies (`Shapely`, `NumPy`, `SciPy`, `ReportLab`) preserves their `LGPL-3.0-or-later` reusability while the integrated `AGPL-3.0-or-later` web app interoperates cleanly with `Seamly2D` / `OpenSloper` via `.vit`/`.smis` XML files.
