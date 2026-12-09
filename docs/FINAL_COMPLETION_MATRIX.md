# PRAMREKHA Final Completion Matrix

Updated 2026-12-09. Current release status is distinct from historical evidence retained in [PRODUCT_COMPLETION_MATRIX.md](../PRODUCT_COMPLETION_MATRIX.md).

| Capability | Status | Evidence / next action |
|---|---|---|
| Loopback backend and disposable QA storage | VERIFIED | Final listener check shows PID 67120 on 127.0.0.1:8000; health is ok and capabilities reports gemini-3.5-flash-lite / requires_configuration. Earlier runtime check identified PID 71424 with retired gemini-2.5-flash and no key; it is not the current listener. Disposable DB/source paths are under .qa-temp/gemini-release-fcf1af52f37947b7b12a12cdd1721510. Root DB was not opened. |
| Existing project/entity, CSV, review and deterministic assessment workflow | VERIFIED | Fresh browser created project/entity, uploaded three rows, confirmed two claims, left one missing-time claim pending, and showed Contradicts / VALUE_CONFLICT / Comparability Pass for comparable synthetic claims. |
| PDF upload, page extraction, and original provenance | VERIFIED | Fresh browser upload returned 201, displayed page 1 text and source metadata; stored file hash matched the UI hash. |
| PNG upload and original provenance | VERIFIED | Fresh browser upload retained the PNG; stored hash matched the UI hash. |
| Gemini adapter and schema validation | IMPLEMENTED_NOT_VERIFIED | Backend `google-genai` adapter and structured schema exist; mock tests cover valid/invalid responses and sanitized errors. No live accepted-key request. |
| Gemini model default | VERIFIED | Default changed to `gemini-3.5-flash-lite`, documented replacement for retired `gemini-2.5-flash`; official pricing lists free standard input/output for this model. This does not verify project access/quota. |
| Gemini credentials/live request | BLOCKED | Two previously supplied credentials were rejected with HTTP 400 `INVALID_ARGUMENT`; current backend has no key. Owner must create/verify an eligible Gemini API key in AI Studio and configure it only in the backend process environment; do not enable billing. |
| Consent and safe failure | VERIFIED | Browser displayed explicit external-send confirmation; rejecting it sent no AI request. Automated API tests cover missing confirmation and safe provider errors. |
| Live AI observations, provenance and pending review | BLOCKED | No provider response or AI-generated claim exists; PDF/image AI and AI claim review remain unverified. |
| Browser integration excluding live AI | VERIFIED | Fresh run covered onboarding, CSV review/assessment, PDF page extraction, PNG integrity, consent rejection, theme/project refresh persistence and 390x844 responsive layout. AI success is not included. |
| Authenticated identity and project-level authorization | NOT_IMPLEMENTED | No backend principal, route authorization or project isolation enforcement. Keep local-only; team/shared/public use is blocked until identity, role/scope and actor/migration design is approved and implemented. |
| Production deployment security | BLOCKED | No authentication/authorization and no multi-tenant boundary. Not safe for LAN/public deployment. |
| Regression suite and production build | VERIFIED | Fresh rerun: backend 58 passed (one TestClient deprecation warning); frontend 9 passed; production build passed. |
| Local demonstration readiness | VERIFIED | Trusted local demonstration with synthetic/local evidence and loopback-only services; live Gemini is not verified. |
| Controlled pilot readiness | BLOCKED | Authentication, project authorization and an approved audit actor model are absent. |

**Release verdict:** Ready for a trusted local demonstration using synthetic/local data on loopback. The Gemini demonstration remains blocked until an accepted free-tier credential is securely configured and one real extraction plus AI review is verified. Controlled pilot and production deployment remain blocked by missing authentication and project authorization. No billing was enabled and no confidential evidence was sent externally.
