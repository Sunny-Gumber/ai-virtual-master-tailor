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

## Quick Start — Mobile Access on a Vultr 0.5 vCPU VM or Home Wi-Fi

NAVIC is tuned to run smoothly in **~220–280 MB total RAM** (Next.js standalone + single-worker FastAPI + memory-tuned PostgreSQL 16), making it ideal for an entry-level **Vultr 0.5 vCPU (512 MB–1 GB RAM)** VM or a home laptop.

### Option A: One-Command Deploy on Your Vultr 0.5 vCPU VM (Mobile Access Anywhere on 4G/5G)

SSH into your Ubuntu/Debian Vultr VM and run:

```bash
git clone https://github.com/Sunny-Gumber/ai-virtual-master-tailor.git
cd ai-virtual-master-tailor
bash scripts/deploy_vultr.sh
```

What [`scripts/deploy_vultr.sh`](scripts/deploy_vultr.sh) does automatically:
1. Creates a **2 GB swapfile** if RAM ≤ 2 GB so the Next.js build never runs out of memory on 512 MB–1 GB VMs.
2. Installs Docker Engine if missing.
3. Generates strong random `POSTGRES_PASSWORD` and `JWT_SECRET_KEY` secrets in `.env`.
4. Starts PostgreSQL 16 (auto-migrated via Alembic), FastAPI + all 4 NAVIC engines, and Next.js standalone on port `80`.
5. Prints your mobile URL (`http://<YOUR-VULTR-IP>`).

**Want automatic free HTTPS + "Add to Home Screen" mobile app icon?** Point a domain (or use free `<YOUR-IP-WITH-DASHES>.nip.io`) and run:

```bash
NAVIC_DOMAIN=your-domain.com bash scripts/deploy_vultr.sh
```

### Option B: Run on Your Laptop & Open on Your Phone Over Home Wi-Fi

```bash
git clone https://github.com/Sunny-Gumber/ai-virtual-master-tailor.git
cd ai-virtual-master-tailor
docker compose up -d --build
```

Then open `http://<YOUR-LAPTOP-WIFI-IP>:3000` in Chrome or Safari on your phone (connected to the same Wi-Fi).

---

## Current Implementation Status (Implemented vs. Planned)

| Phase / Track | Current Status | Location |
|---|---|---|
| **Phase 1:** Open-source research, architecture, schema design, risk register | **Implemented on `main`** | `docs/` |
| **Open-Source Licensing & CI:** `AGPL-3.0`/`LGPL-3.0`/`CC-BY-SA-4.0` texts, DCO 1.1, GitHub Actions CI (Gitleaks, license/DCO checks, PostgreSQL 16 backend CI, Next.js frontend CI) | **Implemented on `main`** (PR #2) | `LICENSES/`, `.github/` |
| **Phase 2:** Monorepo (`apps/web`, `services/api`), PostgreSQL 16 + Alembic, Argon2id/JWT auth, RBAC, Customer & Measurement Studio (4-part ease separation, in/cm, Front/Back/Side SVG diagrams, warnings, history diffs, `.vit` XML) | **Implemented on `main`** (PR #1) | `apps/web/`, `services/api/` |
| **Phase 3:** Standalone `LGPL-3.0` Pattern, Fabric & 1:1 PDF Engines + 4-Step Raw-Cloth-to-Finished-Garment Cut & Stitch Studio | **Implemented on `main`** (PR #3) | `packages/{pattern,fabric,pdf}-engine/`, `apps/web/src/app/studio/` |
| **Phase 4:** Full 18-Garment Library (13 Indian Ladies' + 5 Western), 14-Lesson Beginner Tailoring Academy (`/learn`), Free Offline + Optional Local Ollama AI Master Tailor (`/assistant`) | **Implemented on `main`** (PR #4) | `packages/pattern-engine/`, `packages/knowledge-base/`, `apps/web/src/app/{learn,assistant}/` |
| **Self-Hosting & Mobile Deployment:** Vultr 0.5 vCPU tuned `docker-compose.yml`, standalone Dockerfiles, automatic HTTPS Caddy profile, PWA manifest, and one-command installer | **Implemented (PR #5)** | `docker-compose.yml`, `infra/docker/`, `scripts/deploy_vultr.sh` |
| **Future Community Track:** Physical toile verification workflow, community template submissions, and multi-language translations | **Planned** | Future `community/` |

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
