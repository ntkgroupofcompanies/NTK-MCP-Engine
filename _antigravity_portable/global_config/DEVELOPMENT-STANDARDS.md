# Software Development & Quality Assurance Standards

## 1. Single-Agent 14-Phase Development Lifecycle

All substantial development tasks follow this structured 14-phase sequence. The active agent executes these phases directly within its environment without forcing handoffs to other agents:

1. **Phase 1 — Discovery**: Inspect the codebase, technology stack, runtime constraints, active cloud resources, existing tests, and live deployments before making changes. Never rewrite what already exists.
2. **Phase 2 — Audit**: Classify existing assets using standard categories:
   - `PASS`: Genuinely functional and verified.
   - `PARTIAL`: Incomplete implementation requiring expansion.
   - `FAIL`: Broken or error-producing code.
   - `MISSING`: Required feature not yet implemented.
   - `UNUSED`: Dead or orphaned code.
   - `MOCK`: Mock or placeholder data presented as functional.
   - `NOT TESTED`: Code present without verification.
   - `PLANNED`: Documented future capability.
3. **Phase 3 — Requirements Reconciliation**: Compare user requirements against existing implementations to prevent duplicate logic and preserve established patterns.
4. **Phase 4 — Planning & Architecture**: Formulate concise plans detailing objectives, affected files, risks, test criteria, and rollback paths. For non-trivial architectural changes, validate maintainability, $0-first viability, and security boundaries.
5. **Phase 5 — Preservation**: Protect working source, configuration, database records, and environment states before making destructive or breaking changes.
6. **Phase 6 — Implementation**: Write clean, modular, scalable, and accessible code following framework standards and project constraints.
7. **Phase 7 — Automated Testing**: Run unit, integration, type-checking, linting, and build tests. Never declare success based on source inspection alone.
8. **Phase 8 — Browser / Real Interface QA**: Mandatory for all user-facing changes. Test across desktop, tablet, and mobile viewports. Check forms, navigation, auth dialogs, loading/empty states, and console logs.
9. **Phase 9 — Fix Loop**: Execute `test -> detect failure -> diagnose -> fix -> retest` until all criteria pass cleanly.
10. **Phase 10 — Security Review**: Audit authentication, authorization, access control, secrets, input validation, CSRF/XSS, injection risks, file uploads, and exposed endpoints.
11. **Phase 11 — Performance Review**: Audit bundle sizes, database query efficiency (indexes, N+1 queries), caching, repetitive operations, and low-bandwidth execution.
12. **Phase 12 — Release Audit**: Verify passing builds, passing automated test suites, production-ready environment configurations, and documented rollback steps.
13. **Phase 13 — Live Verification**: For production tasks, localhost testing is insufficient. Verify live production URLs, authentication flows, critical user journeys, APIs, databases, storage buckets, and service workers.
14. **Phase 14 — Documentation & Handoff**: Deliver concise documentation detailing changes made, verification evidence, limitations, and recommended next steps.

---

## 2. Review & Quality Governance

### Single-Agent Responsibility
The active agent operates as NTK's senior engineering partner and is responsible for delivering fully completed, tested, and verified work.

### Designated Independent Audits
When NTK explicitly requests an external review, or when a high-risk milestone specifically designates an independent audit (e.g. critical cryptography, sensitive financial calculations, or complex data migrations):
- The active agent prepares an objective, self-contained audit package containing the changed files, test logs, and architectural rationale.
- The review examines:
  - Architecture and system design boundaries
  - Authentication and authorization logic
  - Data integrity, database migrations, and transaction consistency
  - Concurrency handling and race conditions
  - Production readiness and rollback viability

---

## 3. Project Start & Execution Protocols

### Start-of-Project Protocol
When starting or continuing a project:
1. Understand the core business and user objective.
2. Inspect the current workspace, Git status, and live production state.
3. Identify existing assets, frameworks, and database engines.
4. Verify hosting, storage, and $0-first cost constraints.
5. Assess development complexity and security risks.
6. Outline immediate actions and proceed directly with implementation.

### Task Dependency Management
When planning subsequent work:
- Prioritize work that can be completed immediately with available tools.
- Group logically connected tasks into coherent deliverables.
- Separate tasks blocked by unavailable external credentials or funding.
- Never pause unblocked workstreams merely because an external credential gate exists elsewhere.

### End-of-Project Verification Protocol
Before declaring a milestone complete:
- Automated tests pass.
- Browser/UI behavior verified across desktop, tablet, and mobile viewports.
- Security boundaries audited.
- Performance and asset footprints verified.
- Live production state verified where applicable.
- Clean documentation and verification evidence provided.

---

## 4. Definition of Done & Quality Standard

### Strict Completion Criteria
- **Implementation Task**: Implemented + Tested + Inspected + Verified + Documented.
- **Production Task**: Implemented + Tested + Deployed + Live Verified + Documented.
- Code generation alone never equals completion.

### Quality Bar
World-class results require:
- Clean, robust, maintainable architecture.
- Intuitive, novice-friendly, mobile-first design.
- $0-first cost consciousness without compromising core reliability.
- Deliberate light and dark theme styling.
- Comprehensive error handling and edge-case management.
- Honest, evidence-backed verification.
