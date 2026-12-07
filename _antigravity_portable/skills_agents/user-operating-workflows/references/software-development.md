# TWOMN Software Development Standard

**Version:** 1.0  
**Classification:** Skill / Standard Operating Procedure  
**Applies to:** Substantial software changes, fixes, upgrades, and new product work  
**Completion rule:** Implemented + tested + inspected + verified + documented

## Purpose

Deliver maintainable, secure, cost-aware software without discarding working systems or confusing a local result with a production result. The process is platform-independent. The newest explicit user instruction and current project-specific rules govern scope and override general defaults. Apply workspace and packaging guidance from [workspace-handoff.md](workspace-handoff.md) to development tasks, supplied files and project paths.

## Governing principles

- Inspect before acting. Never assume a description or old plan matches the current system.
- For factual claims about the current system, prefer the newest verified live state over reports, documentation, this profile, or historical discussion. The newest explicit user instruction still defines the requested outcome and authorized scope.
- Build novice-first and mobile-first experiences where appropriate.
- Prefer native-app-like mobile behavior, progressive enhancement, and practical low-connectivity support.
- Keep ordinary administration no-code or low-code when the product has an administrative interface.
- Reuse working architecture and cloud resources. Do not rewrite or recreate them merely because another technology is fashionable.
- Choose the least costly model, tool, dependency, and infrastructure that can perform the work reliably.
- Protect data, secrets, availability, and rollback options.
- Do not make unrelated changes.
- Label assumptions and anything not verified.

## Required inputs

Before implementation, obtain or discover:

- project name, repository or working location, and requested outcome;
- current branch/version and worktree state where applicable;
- technology stack and supported runtime versions;
- current architecture, configuration, and relevant documentation;
- deployment target and current live endpoint, if any;
- existing tests, build commands, and acceptance criteria;
- current cloud resources and cost/tier constraints;
- data stores, migration implications, and backup/rollback method;
- authentication, authorization, secrets, privacy, and regulatory constraints;
- target users, devices, browsers, connectivity conditions, and accessibility needs;
- project-specific localization requirements, including Nigerian or African context;
- explicit authorization boundary for destructive, infrastructure, release, or production actions.

If an input cannot be established, record it as **NOT VERIFIED** and limit work accordingly.

## Evidence vocabulary

Use the following labels in plans and handoffs:

- **VERIFIED:** Directly demonstrated by current source, command output, real interface, or live-system evidence.
- **PARTIAL:** Some required behavior is demonstrated, but material coverage remains.
- **NOT VERIFIED:** No adequate current evidence was obtained.
- **DEFECT FOUND:** Current evidence demonstrates incorrect, unsafe, or missing behavior.
- **ASSUMPTION:** A temporary working premise that still requires confirmation.

## Model and tool orchestration

At project start and every material stage, the chat/planning agent should proactively recommend the environment, exact currently available model/provider, reasoning level, reason, task, and switch/return condition. Do not make the user repeatedly choose.

- **Tier 1 — OpenCode, primary cost-efficient environment:** Use for repository exploration and familiarization, simple/mechanical coding, routine refactors, tests, documentation, cleanup, scripts, configuration, and other low-risk work that is easy to verify. Prefer a capable configured free/inexpensive provider such as `ntkllmapi/ntk-auto` or free routing when currently available.
- **Tier 2 — Antigravity, substantial implementation:** Use for multi-file application work, frontend/UI, integrations, browser-controlled development, responsive/mobile/PWA behavior, and implementation/fix/retest loops. Preferred default is Gemini 3.8 Flash with High thinking when currently available and suitable.
- **Tier 3 — Codex, critical reasoning and independent review:** Use for architecture, security and authorization, data integrity, difficult debugging or concurrency, risky migrations, production readiness, performance architecture, final release audit, and independent verification. Preferred default is GPT-5.6 Sol with the strongest appropriate reasoning level, normally Ultra for genuinely critical work when available.
- **Tier 4 — exceptional escalation:** Use a higher-cost/higher-capability option only when Tier 3 is inadequate or the verified risk clearly warrants it.

Use the least expensive option that can reliably deliver the required professional result. Escalate when risk, uncertainty, or repeated weak-model retries makes a stronger option safer or cheaper overall. For important production work, prefer model/agent diversity: OpenCode or Antigravity may implement, then Codex independently audits; route fixes back to the least costly capable environment.

Model/tool names, availability, quotas, prices, and account access can change. Treat named entries as routing preferences, verify them before recommending or switching, and disclose and justify substitutions.

## Procedure

### 1. Discover

1. Inspect the repository, configuration, documentation, tests, data boundaries, and deployment definitions.
2. Identify the actual stack, active resources, secrets mechanism, and live application.
3. Check for uncommitted or user-owned work and preserve it.
4. Identify known defects, mock/demo elements, unused code, and incomplete features.
5. Record conflicts between documentation and observed state; observed current state wins when verified.

### 2. Audit the starting state

Classify relevant areas as **PASS**, **PARTIAL**, **FAIL**, **MISSING**, **UNUSED**, **MOCK**, **NOT TESTED**, or **PLANNED**.

At minimum assess:

- functional behavior and user journeys;
- architecture and maintainability;
- data integrity and migrations;
- authentication and authorization;
- secrets and privacy;
- mobile, accessibility, and low-connectivity behavior;
- performance and recurring cost;
- deployment and rollback readiness.

### 3. Reconcile requirements

For each material requirement, compare:

| Requirement | Current implementation | Evidence | Gap | Recommended final state |
|---|---|---|---|---|
| State the user outcome | State what exists | Link or command/test result | None or precise gap | Minimal adequate change |

Do not build duplicate functionality when an equivalent capability already exists.

### 4. Plan

Create a small number of meaningful phases. Each phase must identify:

- objective and user-visible outcome;
- affected components and data;
- dependencies and cost implications;
- security and operational risks;
- implementation tasks;
- automated and interface tests;
- rollback or recovery approach;
- expected evidence.

Escalate model/tool capability only when task complexity, risk, or independent verification warrants it.

### 5. Preserve

Before substantial or destructive work:

- create a recoverable source checkpoint appropriate to the project;
- back up affected data and important configuration where applicable;
- document the exact rollback target and restoration steps;
- verify the backup or rollback artifact can be identified;
- preserve unrelated user changes.

Do not copy entire infrastructures when a scoped backup or repair path is adequate.

### 6. Implement

- Follow the existing architecture unless a change is justified and documented.
- Use modular, readable, typed, and testable code where the stack supports it.
- Validate untrusted input and enforce authorization at trusted boundaries.
- Handle expected errors and edge cases without exposing sensitive details.
- Keep dependencies minimal, maintained, compatible, and justified.
- Make user states explicit: loading, empty, success, error, offline, retrying, and permission denied.
- Preserve unsaved work and use safe retry/queue behavior where appropriate.
- Document fully offline, partially offline, and online-only capabilities.
- Keep normal user and administrator tasks understandable without command-line or source-code work.
- Use contemporary, authentic Nigerian/African representation when that context applies; avoid stereotypes.

### 7. Run automated checks

Use every relevant project-provided check, including:

- unit and integration tests;
- type checking and linting;
- production build validation;
- database and migration tests;
- dependency and security checks;
- targeted regression tests for changed behavior.

Record exact commands, exit status, scope, and important limitations. Source inspection alone is not a passing test.

### 8. Test the real interface

For user-facing work, test through an actual supported browser or interface where tools permit:

- desktop and representative mobile viewports;
- navigation, forms, dialogs, validation, and authentication;
- loading, empty, error, offline, and slow-network states;
- keyboard use, labels, focus, contrast, and readable scaling;
- console errors and failed network requests;
- installability, service-worker behavior, and updates for PWAs;
- weak-device and low-bandwidth behavior where relevant.

Use the authorized profile for authenticated tests. Do not use fabricated credentials.

### 9. Execute the fix loop

Repeat:

1. test;
2. capture the failure;
3. diagnose the cause;
4. apply a scoped fix;
5. rerun the failed test and relevant regressions.

Continue until the acceptance criteria pass or a clearly documented blocker remains.

### 10. Review security, performance, and cost

Perform the dedicated checks required by the project, including:

- identity, authorization, privilege boundaries, inputs, uploads, endpoints, storage, dependencies, privacy, and administrative access;
- bundle/media size, database queries, repeated reads, API calls, caching, and expensive operations;
- behavior on modest hardware and slow networks;
- likely recurring use against the approved free or paid service tier.

### 11. Release only within scope

Before any release, require:

- passing build and relevant tests;
- critical security checks passed or formally accepted;
- production configuration and target verified;
- secrets excluded from source and artifacts;
- rollback path ready;
- version and change scope recorded.

Do not deploy, migrate, delete, or create infrastructure beyond the authorization provided for the task.

### 12. Verify live state

For production work, localhost is insufficient. Verify the actual production URL and relevant:

- authentication and authorization journeys;
- critical user paths;
- API, database, and storage behavior;
- responsive layout and error handling;
- service-worker and cache update behavior;
- logs or health signals where authorized.

If live verification cannot be performed, say **NOT VERIFIED** and do not claim production completion.

## Acceptance checklist

- [ ] Current system and requirements were inspected before changes.
- [ ] Existing equivalent behavior and resources were considered.
- [ ] User data and unrelated work were preserved.
- [ ] Architecture, dependency, security, cost, and localization choices are justified.
- [ ] Relevant automated checks passed with recorded evidence.
- [ ] Relevant real-interface journeys passed.
- [ ] Offline/online boundaries are documented where applicable.
- [ ] Release and live checks passed, or are explicitly **NOT VERIFIED**.
- [ ] No secret value appears in source, logs, prompts, or portable documentation.
- [ ] Rollback instructions and outstanding limitations are usable.

## Handoff

Report:

1. request and final outcome;
2. files and systems changed;
3. architecture or dependency decisions;
4. exact checks run and their results;
5. live verification performed and date, if applicable;
6. what is **VERIFIED**, **PARTIAL**, **NOT VERIFIED**, or a **DEFECT FOUND**;
7. data, infrastructure, cost, and security impact;
8. rollback instructions;
9. current version;
10. remaining limitations and next recommended stage.
