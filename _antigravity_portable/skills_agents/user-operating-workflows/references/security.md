# TWOMN Software Security Standard

**Version:** 1.0  
**Classification:** Skill / Standard Operating Procedure  
**Applies to:** Applications, APIs, repositories, data stores, administrative systems, deployments, and cloud integrations

## Purpose

Protect users, data, credentials, infrastructure, and service availability through evidence-based security work at the real trust boundary. Security review begins read-only; remediation, destructive testing, and production change require appropriate task scope.

## Non-negotiable rules

- Never invent, guess, print, commit, paste into portable profiles, or automatically synchronize credentials.
- Portable configuration may name a variable such as OPENROUTER_API_KEY, but must never contain its value.
- Treat client input, client-side roles, URLs, file names, metadata, and cached identity as untrusted.
- Enforce authorization at every trusted read and mutation boundary, not only in visible controls.
- Preserve data and rollback options before material security changes.
- Do not recreate cloud resources when an existing resource can be safely inspected or repaired.
- Do not claim a security property from source inspection alone when runtime or live-boundary testing is required.
- Redact secrets and personal data from evidence.

## Required inputs

- system scope, data classification, users, roles, and privileged operations;
- architecture, trust boundaries, entry points, and integrations;
- authentication provider and session model;
- authorization policy and data ownership rules;
- storage, database, upload, logging, and backup design;
- deployment environments and current live endpoints;
- secret mechanism and variable names, never secret values;
- threat history, known incidents, and current dependency inventory;
- regulatory or contractual requirements, verified for the applicable jurisdiction and date;
- explicit authorization for active, destructive, account, or production testing.

Unknown current facts must be labeled **NOT VERIFIED**.

## Procedure

### 1. Establish scope and threat model

Identify:

- assets requiring protection;
- actors, roles, tenants, and administrators;
- trust boundaries and identity transitions;
- entry points and outbound integrations;
- plausible misuse, privilege escalation, data exposure, service abuse, and cost-amplification paths;
- consequences for confidentiality, integrity, availability, privacy, and recovery.

Record testing exclusions and stop conditions.

### 2. Review authentication

Verify:

- registration, sign-in, sign-out, recovery, and account deletion as applicable;
- session creation, refresh, expiry, revocation, and device behavior;
- multi-factor or stronger verification where risk requires it;
- provider callback and redirect validation;
- stale-session, account-switch, and concurrent-request behavior;
- rate limits and abuse controls for sensitive flows;
- errors do not reveal whether protected account data exists.

Test the production event boundary where feasible; a helper-only test or UI rerender is not proof that a stale identity cannot reach a backend write.

### 3. Review authorization and isolation

For every sensitive read, create, update, delete, restore, export, and administrative operation:

1. identify the asserted identity;
2. establish the authoritative current identity;
3. verify role, tenant, ownership, and resource state;
4. reject missing, invalid, mismatched, stale, or unauthorized identity;
5. test permitted and denied cases at the trusted boundary;
6. confirm logs do not expose protected content.

Hidden buttons are not authorization. Client-supplied user IDs and roles cannot be trusted without server/rules verification.

### 4. Review input, output, and injection controls

Cover relevant vectors:

- database/query, command, template, path, header, and log injection;
- cross-site scripting and unsafe HTML;
- cross-site request forgery and cross-origin policy;
- server-side request forgery and unsafe redirects;
- malformed structured data and oversized payloads;
- mass assignment, parameter confusion, and duplicate submissions.

Use allowlists and contextual encoding where appropriate. Provide generic public errors and useful private diagnostics without secret leakage.

### 5. Review APIs and exposed services

- Inventory public and internal endpoints.
- Verify authentication, authorization, method, content type, schema, and size limits.
- Apply rate, quota, replay, and idempotency controls based on abuse impact.
- Validate webhooks cryptographically using the provider-supported secret mechanism.
- Remove or protect debug, health, documentation, test, and administrative endpoints as appropriate.
- Check that network exposure and firewall rules match actual need.

### 6. Review files, media, and object storage

- Validate type using content-aware checks where feasible, not extension alone.
- Bound size, count, dimensions, processing time, and storage growth.
- Generate server-controlled storage names and prevent path traversal.
- Separate untrusted uploads from executable/static application paths.
- Enforce tenant/owner access and safe download disposition.
- Strip unnecessary metadata where privacy requires it.
- Scan or quarantine content when the threat model warrants it.
- Test storage rules directly for allowed and denied identities.

### 7. Review secrets and configuration

- Store secrets in the platform's approved secret manager or local private environment mechanism.
- Keep example environment files value-free.
- Exclude credentials from repositories, artifacts, logs, screenshots, prompts, and client bundles.
- Limit permissions, environments, and lifetime.
- Rotate only through an approved, recoverable process.
- If a credential is required, stop and ask TWOMN to enter it privately, then continue after configuration.
- Do not synchronize keys, tokens, private SSH keys, passwords, browser cookies, or machine credentials between machines.

If exposure is suspected, report it without repeating the value and recommend containment/rotation.

### 8. Review dependencies and build chain

- Inventory direct and material transitive dependencies.
- Remove unjustified packages and abandoned code paths.
- Verify lockfiles and reproducible build expectations.
- Review install/build scripts and privileged tooling.
- Check current advisories with authoritative sources when network access is permitted.
- Separate an advisory match from demonstrated exploitability.
- Avoid dependency upgrades unrelated to the scoped remediation unless required.

### 9. Review data privacy and recovery

- Minimize collection and privilege.
- Document purpose, retention, deletion, export, and backup behavior.
- Encrypt in transit and use platform-supported protection at rest.
- Avoid sensitive values in analytics, URLs, logs, notifications, and caches.
- Restrict administrative access and record high-impact actions where appropriate.
- Verify backups can be identified and restoration is controlled.
- Confirm deletion and retention claims against actual behavior.

Verify current Nigerian or other applicable legal requirements before making compliance claims.

### 10. Review client, PWA, and offline risks

- Do not place secrets in browser-delivered code.
- Treat local storage, IndexedDB, service-worker caches, and offline queues as user-accessible.
- Avoid caching sensitive authenticated responses without a documented policy.
- Scope caches and queued writes to the correct current identity.
- Clear or isolate data on sign-out/account switch as required.
- Prevent stale service workers from retaining vulnerable code indefinitely.
- Make sync state truthful and handle conflicts without cross-account leakage.

### 11. Review infrastructure and cost abuse

- Inspect existing account, project, region, resource, and policy before changes.
- Use least privilege and minimal public exposure.
- Verify database, bucket, queue, function, Worker, and server access rules.
- Bound requests, jobs, reads, writes, storage, egress, and third-party spend.
- Preserve scarce free resources and avoid unnecessary recreation.
- Check monitoring and incident signals without exposing sensitive content.

### 12. Test and record evidence

Use safe negative and positive tests:

- anonymous, valid user, other user, expired/stale user, and administrator cases;
- missing, malformed, oversized, duplicated, and replayed inputs;
- direct API/rules access, not UI controls alone;
- upload and storage access;
- sign-out/account switch during an in-flight operation;
- rate/quota boundaries through non-disruptive methods.

For each result record date, environment, version, expected behavior, observed behavior, evidence, and limitation. Never run a test that could harm real users, data, availability, or billing without explicit authorization and a safe plan.

## Severity and remediation

Classify findings by demonstrated impact and realistic likelihood:

- **Critical:** Immediate compromise or catastrophic data/service impact is credible.
- **High:** Serious unauthorized access, data loss, or service abuse is credible.
- **Medium:** Material weakness requiring conditions or limited impact.
- **Low:** Defense-in-depth or constrained issue.
- **Informational:** Observation or improvement without a demonstrated vulnerability.

Remediate the root cause with the smallest adequate change. Add a regression test at the production boundary, preserve rollback, and rerun relevant functional tests.

## Acceptance checklist

- [ ] Trust boundaries, assets, roles, and test scope are documented.
- [ ] Authentication lifecycle and stale-identity behavior were assessed.
- [ ] Authorization was tested for every sensitive operation in scope.
- [ ] Inputs, outputs, APIs, uploads, storage, and dependencies were assessed.
- [ ] Secrets do not appear in portable files, source, evidence, or client artifacts.
- [ ] Privacy, retention, backup, recovery, and admin access were assessed.
- [ ] PWA/offline caches and queues were checked for identity isolation.
- [ ] Cloud exposure and cost-amplification risks were considered.
- [ ] Runtime/live evidence supports claims, or gaps are **NOT VERIFIED**.
- [ ] Remediation did not create unrelated changes or destroy recoverability.

## Handoff

Report:

- scope, system version, environment, and evidence date;
- threat model and highest-risk trust boundaries;
- findings with severity, reproduction evidence, and affected data/users;
- what passed, failed, remained partial, or was not verified;
- secret exposure status without secret values;
- fixes made and regression tests added, if authorized;
- residual risk and required operational action;
- rollback and containment instructions;
- current compliance facts separately from legal assumptions;
- next verification or remediation stage.

