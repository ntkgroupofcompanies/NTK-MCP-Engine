# TWOMN Software Audit Standard

**Version:** 1.0  
**Classification:** Skill / Standard Operating Procedure  
**Default mode:** Read-only and evidence-first  
**Applies to:** Codebases, applications, APIs, data stores, deployments, and infrastructure-linked software

## Purpose

Establish what actually exists, works, fails, remains incomplete, or cannot be verified before fixes or release decisions are made. An audit does not authorize implementation, deployment, data changes, or infrastructure mutation.

## Authority and evidence rules

The newest explicit user instruction defines the current requirement and authorized scope. It does not erase contrary evidence about what the system currently does. When factual-state evidence conflicts, use this order:

1. current verified live state;
2. latest verified project or release report;
3. current project documentation;
4. TWOMN Master Profile and project pack;
5. historical conversation.

Every material conclusion must identify its evidence. Use:

- **PASS:** Requirement is demonstrated by adequate current evidence.
- **PARTIAL:** Some required behavior is demonstrated; a material gap remains.
- **FAIL:** Tested behavior contradicts the requirement.
- **MISSING:** Required component or behavior is absent.
- **UNUSED:** Present but not connected to active behavior.
- **MOCK:** Placeholder or simulated behavior, not production capability.
- **NOT TESTED:** In scope, but no execution evidence was obtained.
- **PLANNED:** Documented future behavior, not current behavior.

Use **NOT VERIFIED** for any factual state that cannot be confirmed. Never convert source presence, a prior claim, or a localhost result into live-production proof.

## Required inputs

- audit objective, scope, and explicit exclusions;
- project requirements and acceptance criteria;
- repository/location, relevant branch/version, and current worktree state;
- production/staging targets and authorized test accounts, if live checks are allowed;
- architecture and deployment documentation;
- known data sensitivity and compliance obligations;
- approved non-destructive commands and browser access;
- cost/tier constraints and active cloud providers;
- date at which evidence is collected.

If authentication or credentials are required, TWOMN must enter or provide them through the proper private mechanism. Do not request secret values for inclusion in the report.

## Procedure

### 1. Freeze the audit boundary

1. Record the request, date, repository/version, target environment, and exclusions.
2. Confirm whether the audit is source-only, local-runtime, staging, or production-inclusive.
3. Record actions that are not authorized, such as fixes, migrations, deployment, deletion, or resource creation.
4. Note pre-existing worktree changes without altering them.

### 2. Discover the system

Inventory:

- application entry points and technology stack;
- packages, services, jobs, and integrations;
- configuration and secret-variable names, never values;
- databases, storage, queues, caches, and external APIs;
- authentication, role, and administrative boundaries;
- build, test, release, and rollback mechanisms;
- existing cloud resources and production endpoints;
- user-facing journeys and supported devices;
- mock, dead, legacy, or experimental paths.

### 3. Build a traceability matrix

| Requirement | Expected behavior | Implementation location | Test/evidence | Status | Gap |
|---|---|---|---|---|---|
| One requirement per row | Observable result | File, service, or route | Current evidence reference | Audit label | Precise remaining work |

Avoid double-counting equivalent features. Separate current, previous, planned, and experimental states.

### 4. Inspect architecture and maintainability

Check:

- separation of concerns and dependency direction;
- duplicated or unreachable logic;
- error handling and observability;
- data contracts and migration safety;
- configuration consistency;
- dependency necessity and supportability;
- compatibility with the actual hosting plan;
- unnecessary complexity or rewrite risk.

### 5. Inspect functional behavior

Test representative happy paths and failure paths:

- onboarding, authentication, and sign-out;
- core create/read/update/delete flows as authorized;
- forms, validation, uploads, downloads, search, and navigation;
- administrative and role-restricted operations;
- loading, empty, permission-denied, retry, and offline states;
- concurrency, duplicate submission, stale session, and interrupted-network behavior where relevant.

Use disposable data or accounts for destructive functional tests, and only when explicitly within scope.

### 6. Inspect user experience

Assess:

- novice comprehension and recoverability;
- mobile-first layout and touch behavior;
- desktop layout and responsive transitions;
- keyboard navigation, labels, focus, contrast, and readable content;
- no-code/low-code administration where required;
- PWA installation, offline shell, service-worker update, and cache behavior;
- performance on modest devices and slow connections;
- authentic Nigerian/African localization when relevant.

### 7. Inspect security and privacy

Assess at least:

- authentication and account lifecycle;
- authorization at every trusted read/write boundary;
- privilege escalation and insecure direct-object access;
- input validation, output encoding, and injection risks;
- session, CSRF, CORS, and transport assumptions as relevant to the stack;
- exposed endpoints, error leakage, logs, and debug modes;
- file type, size, path, malware, and access controls for uploads;
- database and object-storage permissions;
- secret handling and repository history exposure;
- dependencies and supply-chain exposure;
- data minimization, retention, backup, recovery, and administrative access.

Do not exploit beyond the approved test boundary. Stop and report if a check could harm data, users, cost, or service availability.

### 8. Inspect performance and cost

Check:

- bundle and media weight;
- critical request chain and caching;
- duplicate API calls and repeated database reads;
- unbounded queries, loops, jobs, or storage growth;
- inefficient upload/download patterns;
- behavior on weak devices and low bandwidth;
- usage that could exceed the intended Firebase, Cloudflare, Oracle, AlwaysData, Hostinger, GitHub Pages, or other approved tier.

Report cost risk as an estimate or scenario unless current billing/usage is directly verified.

### 9. Inspect deployment and operations

Verify where in scope:

- target project/account, region, service, domain, and environment;
- build artifact and production configuration;
- migration and rollback procedures;
- resource reuse rather than recreation;
- health checks, logs, backups, and recovery;
- actual production URL and critical live journeys;
- service-worker version/update behavior.

### 10. Validate findings

For each finding:

1. reproduce it when safe;
2. record expected and observed behavior;
3. cite file/line, command output, screenshot, log, request, or live URL evidence;
4. assign impact and likelihood;
5. distinguish root cause from symptom;
6. propose the smallest safe remediation;
7. state required retest and rollback implications.

Do not include credentials, personal data, tokens, or other unnecessary sensitive material in evidence.

## Finding format

**ID:** AUD-001  
**Title:** Concise defect or gap  
**Status:** FAIL / PARTIAL / MISSING / other audit label  
**Severity:** Critical / High / Medium / Low / Informational  
**Affected scope:** User, role, component, environment  
**Requirement:** Expected behavior  
**Evidence:** Reproducible current proof  
**Observed:** What happened  
**Impact:** Security, data, usability, availability, cost, or maintainability  
**Root cause:** Verified or clearly labeled hypothesis  
**Recommendation:** Minimal adequate remediation  
**Retest:** Exact acceptance check  
**Limitations:** Anything not established

## Audit acceptance checklist

- [ ] Scope, version, environment, date, and exclusions are explicit.
- [ ] The current worktree and live target were not silently assumed.
- [ ] Requirement coverage is traceable to current evidence.
- [ ] Source inspection and execution evidence are distinguished.
- [ ] Mobile, accessibility, offline, security, performance, and cost were considered where relevant.
- [ ] Existing resources and working architecture were identified before recommending replacements.
- [ ] Findings are reproducible and do not expose secrets.
- [ ] Unknowns are labeled **NOT TESTED** or **NOT VERIFIED**.
- [ ] No unauthorized fix, deployment, migration, or destructive test occurred.

## Handoff

Provide:

- executive verdict and highest-risk findings;
- scope, target, version, evidence date, and exclusions;
- traceability matrix and ordered findings;
- tests and commands run, including failures;
- live-interface coverage and screenshots where applicable;
- security, data, cost, and operational risks;
- items not tested or not verified;
- prioritized remediation sequence with retest criteria;
- a clear statement that remediation and release require their own authorization when not already in scope.
