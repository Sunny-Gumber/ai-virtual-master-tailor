# Security Policy — NAVIC (Open-Source Virtual Master Tailor)

NAVIC is an open-source, publicly accessible platform that stores **private customer body measurements**. Protecting user accounts and customer data isolation is a top priority.

## Reporting a Vulnerability

If you discover a security or privacy vulnerability (such as an authentication bypass, cross-account customer data leak, XML/XXE parsing flaw, or export authorization issue):

1. **Do NOT open a public GitHub issue** describing an active exploit.
2. Report it privately using GitHub **Private Vulnerability Reporting** (Security tab → *Report a vulnerability*) or contact the repository maintainer directly.
3. Include reproduction steps, affected endpoints/files, and any suggested mitigation.

We aim to acknowledge reports within 48 hours and release a fix promptly.

## Security Guarantees

- **Strict User & Customer Isolation:** Public access to NAVIC never exposes private customer profiles, measurements, history snapshots, or exported PDFs. Unauthorized lookups return `404`.
- **Password Security:** Passwords are hashed with **Argon2id**.
- **Safe XML Parsing:** Seamly2D `.vit`/`.smis` XML imports are parsed with `defusedxml` to prevent XXE and entity expansion attacks.
- **Audit Logging:** Authentication events, customer edits, measurement updates, and exports are written to an append-only `audit_logs` table.

## Self-Hosting Security Checklist

Before exposing a self-hosted NAVIC instance to the public internet:

1. Generate a unique, cryptographically random `JWT_SECRET_KEY` (at least 32+ random bytes). Never use development defaults.
2. Use a strong, unique PostgreSQL password and restrict database port `5432` from public internet exposure.
3. Terminate TLS/HTTPS via a reverse proxy (Caddy, Nginx, or Traefik).
4. Restrict `CORS_ORIGINS` strictly to your deployed web domain.
5. Configure automated encrypted PostgreSQL backups (`pg_dump`) and keep exported PDF storage outside public static directories.
6. If enabling an AI provider, prefer a locally hosted model (e.g., Ollama on a private Docker network) so customer context never leaves your server.
