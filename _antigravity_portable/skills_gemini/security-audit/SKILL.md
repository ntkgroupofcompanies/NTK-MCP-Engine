---
name: security-audit
description: >-
  Perform an adversarial pre-release white-box security audit on the user's
  own project to uncover loopholes, auth/RBAC bypasses, injection, secret leaks,
  business-logic flaws, and deployment risks before publishing. Use when the user
  says "/security-audit", "$security-audit", "audit this repo for loopholes",
  "hack my project to test it", or "security check before release".
---

# Security Audit: Pre-Release Loophole Hunter

Perform a disciplined, evidence-backed defensive security audit on the user's own codebase so loopholes are found and patched before public release.

## Hard Boundaries

1. **Authorized targets only:** Audit only the repository, local workspace, or local staging/emulator explicitly requested by the user. Never probe external third-party systems, live production funds, or unrelated hosts.
2. **Audit vs. edit separation:** If the user asks for an audit/review only, do **not** modify application code—report verified findings with exact file/line references. Patch code only when the user asks to fix findings (or explicitly approves fixes).
3. **Secret hygiene:** Never print full `.env` secrets, API keys, passwords, or private tokens in chat, reports, or test fixtures. Redact all detected secret values (`sk-...****`).
4. **No unverified claims:** Never report a vulnerability as fixed unless an executable test or deterministic check ran after the fix and proved the exploit path fails closed.

## Phase 1: Map the Attack Surface

Before running checks, inspect the actual codebase to identify:
1. **Stack & runtime:** e.g., Laravel/PHP, React/TypeScript/Vite, Python/FastAPI, Node/Deno, Firebase Spark (Auth + Firestore/Storage Rules), SQLite/PostgreSQL/MySQL, Docker/Hostinger/Cloudflare config.
2. **Entrypoints:** public vs. authenticated routes, API endpoints, webhooks, background jobs/queues, file upload handlers, and client-side env/config.
3. **Trust boundaries & roles:** guest, unverified/pending user, standard user, tenant/school/org member, admin, super-admin, external webhook caller, and any untrusted content passed to AI/LLM prompts.

## Phase 2: Free Deterministic Baseline Scans ($0)

Run only the checks relevant to the detected stack (skip unavailable tools and note them accurately):
- **Secrets & tracked sensitive files:** Check `.gitignore` and scan tracked files (`git ls-files`, `rg`, or `gitleaks` if installed) for committed `.env`, service-account JSONs, private keys, or hardcoded tokens.
- **Dependency vulnerabilities:** Run `composer audit` (PHP), `npm audit` / `pnpm audit` (JS/TS), or `pip-audit` (Python) where lockfiles exist.
- **Framework route/rule inspection:**
  - Laravel: inspect `routes/*.php`, middleware groups, `$fillable`/`$guarded`, `FormRequest` `authorize()` methods, and `php artisan route:list` when available.
  - Firebase: inspect `firestore.rules`, `storage.rules`, `firebase.json` headers/rewrites, and emulator rules tests if configured.
  - FastAPI/Node: inspect dependency-injected auth guards, CORS config, Pydantic/Zod schemas, and raw SQL queries.

## Phase 3: Adversarial Loophole Checklist

Test every relevant category against real code paths (do not invent theoretical issues without checking the code):

### 1. Authentication, Sessions & Registration
- Can disabled registration, invite-only, or pending-approval states be bypassed via direct API/POST calls?
- Are password reset, OTP, or OAuth state/nonce checks rate-limited, single-use, and timing-safe?
- Are session cookies `HttpOnly`, `Secure`, `SameSite`, and regenerated on privilege change?
- Is there a race condition on first-user / Super Admin bootstrap?

### 2. Authorization, RBAC & IDOR (Highest Priority)
- **Horizontal (IDOR):** Can User A read, update, export, or delete User B's or Tenant B's records by changing an `id`, `uuid`, `slug`, or `tenant_id` / `school_id`?
- **Vertical (Privilege Escalation):** Do admin routes enforce server-side role/status middleware, or only hide UI buttons?
- **Mass assignment / over-posting:** Can a request inject `role`, `is_admin`, `status`, `plan`, `verified_at`, or `balance` into `Model::create($request->all())` or update endpoints?
- **Plan/entitlement enforcement:** Are paid/module gates enforced on the backend rather than only in React/Blade?

### 3. Injection, XSS, SSRF & File Uploads
- SQL injection via string concatenation, `DB::raw`, `whereRaw`, or unvalidated `sort`/`orderBy` column names.
- Stored/reflected XSS (`{!! ... !!}`, `dangerouslySetInnerHTML`, unsanitized Markdown/HTML rendering).
- SSRF on URL fetchers, webhooks, PDF generators, or image proxies (missing private-IP / localhost / metadata-IP blocks).
- File upload flaws: missing server-side MIME + extension allowlist, oversized uploads, path traversal (`../`), or user uploads stored inside an executable public directory.

### 4. Business Logic, Money, Quotas & Webhooks
- Negative/zero/overflow quantities, discounts > 100%, or floating-point math instead of `Decimal`/integer minor units for currency or trading.
- Race conditions (TOCTOU) on wallet debits, coupon redemptions, quota checks, or order placement without DB transactions/row locks.
- Webhooks (Paystack, Stripe, exchange callbacks, etc.) missing HMAC signature verification, timestamp replay checks, or idempotency keys.
- Missing rate limits on login, signup, password reset, public forms, or AI-calling endpoints (quota/cost drain).
- Test/paper vs. live environment leaks (e.g., paper mode flags overridable from client input).

### 5. Frontend, Config & Hosting Exposure
- Server secrets accidentally exposed in `VITE_*`, `NEXT_PUBLIC_*`, or inline Blade/HTML payloads.
- Misconfigured CORS (`Access-Control-Allow-Origin: *` paired with credentials).
- Publicly accessible backups, `.git`, `.env`, debug pages (`APP_DEBUG=true`), or unauthenticated admin/metrics endpoints.
- Permissive Firestore/Storage rules (`allow read, write: if true;`, or users allowed to write their own `role`/`credits`/`approved` fields).

### 6. AI / LLM Trust Boundaries (if applicable)
- Untrusted text (user input, scraped pages, uploaded docs, emails) concatenated into prompts that can trigger tool calls, DB writes, or outbound HTTP without deterministic validation.
- AI output treated as sole authority for permissions, eligibility, financial amounts, or destructive actions without deterministic checks.

## Phase 4: Prove & Patch (When Authorized)

1. For each confirmed `Critical` or `High` loophole, write a minimal automated test (unit/feature/emulator test using synthetic local fixtures—never live data) showing the unauthorized action currently succeeds (or fails inadequately).
2. Apply the smallest, idiomatic fix in the codebase (e.g., policy/middleware check, explicit field allowlist, DB transaction + lock, signature verification, Firestore rule constraint).
3. Re-run the security regression tests and relevant existing test suite to verify the fix without breaking legitimate behavior.

## Phase 5: Report Format

Deliver a concise, scannable pre-publish security report:
- **Release Verdict:** `READY` | `NEEDS FIXES BEFORE RELEASE` | `BLOCKED`
- **Scope & Checks Run:** Exact files/modules inspected, commands run, and any unverified areas (e.g., missing live config or emulator).
- **Findings (ordered Critical → Low):**
  - `[SEVERITY] Short Title` — `path/to/file:line`
  - **Loophole:** Concrete way an attacker or misbehaving client can abuse it.
  - **Impact:** What data, money, privilege, or quota is at risk.
  - **Fix / Status:** Exact patch or remediation (`Verified Fixed` with test name, or `Open`).
- **Top 3 Immediate Actions:** Ordered by risk reduction before going public.
