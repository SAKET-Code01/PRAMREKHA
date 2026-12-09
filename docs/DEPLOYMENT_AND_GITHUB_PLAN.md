# Deployment and GitHub Preparation Plan

Status date: 2026-12-09. This is an implementation and release plan based on the current checkout. It does **not** certify production readiness or authorize a push.

## Current verified repository facts

- Branch `main`, HEAD `c98d115eab9a961b8e296929425e03c5633fd86c`; no Git remote is configured.
- Many application, test, and documentation files are currently untracked; `README.md` is modified. Preserve them and review individually before staging.
- The root `pramrekha.db` exists and `.gitignore` ignores `*.db`; never stage it.
- `.gitignore` currently excludes `.venv`, Python caches, DBs, `.env`, source uploads, `node_modules`, `dist`, coverage and `.qa-temp`.
- No Dockerfile, Compose file, deployment manifest, package lockfile or pyproject metadata was found in the inspected paths.
- Frontend package uses floating `latest` versions for React, React DOM, TypeScript and related tooling; pin and lock dependencies before reproducible CI/release.
- Backend README says local only; no API authentication or project authorization. Public/shared deployment is blocked.
- Startup applies Alembic and seeds a synthetic commissioning fixture. Deployment must not seed demo data into a real user database without an explicit environment-controlled choice.
- PostgreSQL deployment compatibility is unverified.

## Deployment path (gated)

### Gate 0 — Local release candidate

1. Resolve the active API DB/source mapping; do not use the ambiguous active process for release checks.
2. Create a fresh disposable SQLite DB and isolated source directory; verify migrations, startup, health, upload, review, comparison, restart persistence and backup/restore procedure.
3. Rerun backend tests, frontend tests and production build; add CI with pinned dependencies and a lockfile.
4. Run browser E2E on a verified disposable stack and archive actual screenshots/logs.
5. Check startup seeding is explicitly controlled and cannot pollute a non-demo deployment.

### Gate 1 — Private pilot architecture

Before any shared network deployment, implement and verify authentication, project/resource authorization, tenant isolation, secure secret management, TLS termination, restrictive CORS, rate limits, safe file storage, backup/restore, retention policy, audit integrity, monitoring and incident response. Add threat-model review and security tests. The current local unauthenticated app must not be exposed to LAN or public traffic.

### Gate 2 — Deployment target decision

After Gate 1, choose a target based on data residency, access, operating ownership, budget, availability and backup requirements. Keep API and worker processes private; expose only a TLS-terminated web/API ingress. Use managed PostgreSQL only after migrations and persistence behavior are validated there. Store source evidence in a private object store or protected volume with integrity checks and lifecycle policy. Keep Gemini credentials in the platform secret manager; never pass them to Vite/browser builds. Verify external-processing consent and provider retention terms before sending real evidence.

### Operations checklist

- Separate dev/staging/prod settings and databases.
- Startup: migrate once as a controlled release step, then serve; avoid every worker racing migrations/seeding.
- Health/readiness endpoints; structured redacted logs; no source text, tokens, API keys or sensitive metadata in logs.
- Bounded uploads and parser isolation; malware scanning integration point; storage quota monitoring.
- Database and source-file backups with periodic restore test.
- Migration backup, forward/rollback plan, compatibility window and tested recovery.
- Pin Python/npm versions and dependencies; lock npm packages; generate an SBOM and scan dependency advisories.
- No public deployment until auth, authorization and tenant boundaries are tested.

## GitHub preparation (no push performed)

### Before staging

1. Create and verify a complete working-copy backup that safely handles locked files; the first archive attempt failed and is not a valid backup.
2. Review `git status --short` and inventory each untracked path. Classify source/tests/docs/config versus generated data, databases, uploads, logs, caches and credentials.
3. Inspect `.gitignore`; add explicit patterns for local secrets and runtime artifacts only after checking legitimate fixture needs. Check tracked and untracked secret exposure with a scanner that reports filenames/findings without printing secret values.
4. Confirm `.env*`, `*.db`, `data/source-files/`, `.qa-temp/`, logs, `.venv/`, `node_modules/` and `dist/` remain excluded. Keep synthetic, non-sensitive fixtures intentionally included.
5. Review `git diff -- README.md` and every intended file; do not stage all files indiscriminately.
6. Pin JS dependency versions and create `package-lock.json`; pin or bounds-check Python dependencies and document supported runtime versions.
7. Add CI for Python tests/migration validation and frontend tests/build on disposable state.

### Push sequence (future, after user review)

1. Choose/create the intended private GitHub repository and confirm visibility, owner and license. Do not publish without that choice.
2. Create a feature branch from the agreed baseline. Stage explicit reviewed paths only.
3. Inspect `git diff --cached --stat` and full staged diff; verify no DB, source evidence, secrets, logs, generated output, or unrelated files.
4. Run secret scan, full tests, migration tests against temporary DB, frontend tests/build, and CI.
5. Commit with a descriptive message; inspect commit contents.
6. Configure the remote only after confirming the repository URL and visibility; push the feature branch, not directly to protected `main`.
7. Open a PR with test evidence, data/security limitations, migration notes, and deployment gates. Require review before merge.

No remote is configured and no files were staged, committed, or pushed during this preparation.

## Current blockers

- API PID 45320 runtime database/source paths remain unverified; do not call it.
- Browser host has previously been unavailable; browser release acceptance is pending fresh access.
- Gemini live request has not been verified; only use an already configured secret and do not enable billing.
- Authentication/authorization, PostgreSQL validation, deployment manifests, pinned JS lockfile, CI and backup/restore verification remain incomplete.
- A verified complete backup is still pending because active files in `.qa-temp` were locked during the initial archive attempt.
