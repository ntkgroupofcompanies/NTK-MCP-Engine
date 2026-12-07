# Project Operating Intelligence — [PROJECT_NAME]

> **Scope:** Project-specific operational standard for `[PROJECT_NAME]`. Complements the global NTK Operating Standard (`~/.gemini/config/AGENTS.md`).

---

## A. Project Identity
- **Project Name:** [PROJECT_NAME]
- **Purpose:** [One-sentence explanation of the core user problem and solution]
- **Primary Users:** [Target audience, e.g. Nigerian SMEs, mobile retail consumers, administrators]
- **Current Phase:** [Discovery / Active Development / Staging / Production Maintenance]
- **Latest Verified Milestone:** [Milestone identifier, date, and verifiable outcome]
- **Authoritative Source References:** [Links or paths to specs, user handoff, or schema docs]

---

## B. Verified Technology Stack
- **Frontend:** [e.g., React 19, Vite, Tailwind CSS v4, TypeScript]
- **Backend:** [e.g., Laravel 12, PHP 8.4 / Node.js Express / Python FastAPI]
- **Database:** [e.g., MySQL 8.4, PostgreSQL 18, SQLite 3, migrations engine]
- **Authentication:** [e.g., Laravel Sanctum, Firebase Auth, Session RBAC]
- **APIs & Integrations:** [e.g., RESTful endpoints, Paystack/Flutterwave, WebSockets]
- **Hosting / Cloud:** [e.g., Hostinger VPS, Namecheap, Firebase Spark, Cloudflare]
- **Testing Suites:** [e.g., Pest, PHPUnit, Vitest, Playwright, Jest]

---

## C. Development Environment
- **Selected Environment:** [Native Windows | WSL (Ubuntu) | Docker Compose | Hybrid]
- **Rationale:** [Brief reason why this environment was chosen over alternatives]
- **Verified Daily Commands:**
  ```bash
  # Setup & Dependencies
  [composer install / npm install / uv sync]

  # Dev Server Startup
  [npm run dev / php artisan serve / docker compose up -d]

  # Database Migrations & Seeds
  [php artisan migrate / npm run db:migrate]

  # Automated Test Suite
  [npm test / php artisan test / npx playwright test]

  # Production Build Check
  [npm run build]

  # Shutdown & Cleanup
  [docker compose down / stop commands]
  ```

---

## D. Project Architecture
- **Directory Layout:**
  - `src/` or `app/`: [Description of core logic]
  - `resources/` or `frontend/`: [UI presentation layer]
  - `database/`: [Migrations, factories, seeders]
  - `docs/handoff/`: [Continuity records, active tasks, decisions]
- **Core Business Rules:** [Key domain invariants that must never be broken]
- **Data Flow & Boundaries:** [How requests flow from UI -> Controller -> Service -> DB]
- **Security Invariants:** [RBAC gates, CSRF protection, input sanitation, secret handling]
- **AI Integration (if present):** [Provider routing, AI-OFF fallback behavior, token limits]

---

## E. Required Tools & Skills
- **Activated MCP Servers:** [e.g., `browseros-neo`, `playwright`]
- **Active Skills:** [e.g., `frontend-design`, `accidental-data-loss-prevention`]
- **Browser QA Tool:** [BrowserOS Neo for manual/authenticated checks; Playwright for CI/regression]
- **EGM Review Stage:** [Specify which milestones require `egm-design` or `egm-implementation-readiness`]

---

## F. Implementation Rules
- **Coding Conventions:** [Linting rules, strict typing, naming conventions]
- **UI/UX Standards:** Mobile-first responsive layout (>=48px touch targets), novice-first wording, intentional dark/light modes, clear recovery/empty states.
- **Database Safety:** Zero raw destructive queries without recovery checks; always write safe rollback migrations.
- **Prohibited Shortcuts:** No suppressing test failures; no mock data presented as live verified; no hardcoded secrets or credentials.

---

## G. Quality & Acceptance Gates
Before declaring any task complete, satisfy these concrete gates:
1. **Type & Lint Check:** [e.g., `npm run lint` / `npx tsc --noEmit` exits 0]
2. **Automated Unit & Integration Tests:** [All project test suites pass cleanly]
3. **Real Browser / Viewport QA:** [Verified on desktop, tablet, and mobile viewports]
4. **Security & Secrets Check:** [Zero committed `.env` files or exposed tokens]
5. **Acceptance Criteria Verification:** [Every item in the task specification proven with evidence]

---

## H. Continuity & Recovery
- **Canonical Status Record:** `docs/handoff/CURRENT_STATE.md`
- **Active Task Backlog:** `docs/handoff/TASKS.md`
- **Architectural Decision Records:** `docs/handoff/DECISIONS.md`
- **Known Blockers:** [List any unresolved external dependencies or credentials]

---

## I. Deployment Rules
- **Target Platform:** [Production host / URL]
- **Deployment Safeguards:** Staging verification required prior to production release; zero live deployment without explicit NTK authorization.
- **Packaging:** Create `DEPLOY_MANUAL/` with manifest only upon explicit packaging request.
