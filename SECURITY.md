<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Security Policy — NAVIC (Open-Source Virtual Master Tailor)

NAVIC is an open-source tailoring platform designed to keep **customer body measurements strictly private per user account**, even on publicly accessible instances.

## Reporting a Vulnerability

If you discover a security or privacy vulnerability (such as an authentication bypass, cross-account customer data leak, XML/XXE parsing flaw, or export authorization issue):

1. **Do NOT open a public GitHub issue** describing an active exploit.
2. Report it privately using GitHub **Private Vulnerability Reporting** (Security tab → *Report a vulnerability*) or contact the repository maintainer directly.
3. Include reproduction steps, affected endpoints/files, and any suggested mitigation.

We aim to acknowledge reports within 48 hours and address confirmed vulnerabilities promptly.

## Security Controls (Implementation Status)

- **Implemented in Phase 2 (In Review — PR #1):**
  - Argon2id password hashing and JWT access/refresh authentication.
  - Role-Based Access Control (`admin`, `tailor`, `boutique_staff`, `learner`).
  - Strict owner-scoped (`owner_user_id`) isolation for customer profiles, measurement records, history snapshots, and custom fields (returning `404` on unauthorized IDs).
  - XXE-safe `.vit`/`.smis` XML parsing via `defusedxml`.
  - Append-only `audit_logs` for auth, customer, measurement, and `.vit` events.
- **Implemented in PR #2 (CI):**
  - Automated Gitleaks full-history secret scanning on Pull Requests and pushes to `main`.
- **Planned Hardening (Before Public Production Hosting):**
  - Startup guard refusing to boot in `production` mode if `JWT_SECRET_KEY` is unset, weak, or matches a development default.
  - Rate limiting on public registration/login endpoints and authenticated streaming for exported PDFs (Phase 9).

## Self-Hosting Security Checklist

Before exposing a self-hosted NAVIC instance to the internet:

1. Generate a unique, cryptographically random `JWT_SECRET_KEY` (at least 32+ random bytes). Never use development defaults.
2. Use a strong, unique PostgreSQL password and block public internet access to port `5432`.
3. Terminate TLS/HTTPS via a reverse proxy (Caddy, Nginx, or Traefik).
4. Restrict `CORS_ORIGINS` strictly to your deployed web domain.
5. Configure automated encrypted PostgreSQL backups (`pg_dump`) and store exported files (Phase 9+) outside public static web roots.
6. If enabling optional AI assistance (Phase 8), prefer a locally hosted model (e.g., Ollama on a private Docker network) so customer context does not leave your server.
