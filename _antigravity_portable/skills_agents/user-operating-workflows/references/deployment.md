# TWOMN Deployment and Live Verification Standard

**Version:** 1.0  
**Classification:** Skill / Standard Operating Procedure  
**Applies to:** Application releases, configuration changes, migrations, and infrastructure-linked deployments

## Purpose

Release changes safely to the correct existing environment, preserve recovery, control cost, and prove the production result. A successful local build or deployment command is not a successful live release.

## Required inputs

- explicit deployment scope and authorization;
- project, repository, branch/commit/version, and artifact;
- target account, provider, project/service, environment, region, and production URL;
- current architecture and inventory of existing resources;
- hosting plan capabilities and cost constraints;
- build, test, migration, health-check, and live-acceptance commands;
- data backup and rollback procedures;
- configuration and secret-variable names, never secret values;
- maintenance window, expected user impact, and responsible contact;
- service-worker/cache update plan for PWAs;
- current monitoring/log access where authorized.

Any unresolved target or current-state fact is **NOT VERIFIED** and blocks mutation of that element.

## Deployment invariants

- Discover before creating. Repair or reuse the canonical resource where practical.
- Never delete or recreate an existing project, server, database, bucket, namespace, DNS zone, repository, or domain merely to simplify deployment.
- Preserve source, data, important configuration, and a workable rollback path.
- Keep credentials in the provider-approved secret mechanism; do not put values in code, prompts, logs, or portable documents.
- Deploy only the requested project and environment.
- Prefer free or low-cost capacity where feasible and document recurring cost implications.
- Stop when the observed target differs materially from the approved target.
- Do not claim production success until the actual live service passes its acceptance checks.

## Procedure

### 1. Confirm release identity

Record:

- requested outcome and approved scope;
- source branch/commit or equivalent immutable identifier;
- release version and change summary;
- exact target account/project/service/environment/region/domain;
- current production version where verifiable;
- deployer identity and time window without exposing credentials.

Check the worktree and artifact for unintended changes.

### 2. Audit the target read-only

Before mutation:

- inventory existing applications, servers, Workers/functions, databases, buckets, namespaces, DNS, domains, certificates, and repositories in scope;
- identify the canonical resource and current configuration;
- compare live architecture with documentation;
- inspect current usage, quotas, free-tier constraints, and likely cost impact;
- confirm backup, monitoring, logs, and rollback mechanisms;
- record drift and unknowns.

Do not create a replacement until repair/reuse has been considered and any creation is explicitly justified.

### 3. Apply provider constraints

When applicable:

- **Firebase:** Prefer the Spark/free tier where feasible; estimate Firestore reads/writes, storage, bandwidth, authentication, and API usage; avoid designs that unexpectedly require paid services.
- **Cloudflare:** Inspect existing DNS, Workers, R2, KV, gateways, APIs, routes, and edge logic before adding resources.
- **Oracle Cloud:** Prefer Always Free resources where practical; protect scarce free resources from unnecessary termination or recreation.
- **AlwaysData:** Use free capacity where sufficient; justify a small paid plan before adoption.
- **Hostinger:** Match the deployment to capabilities actually included in the current plan.
- **GitHub Pages:** For a Pages-only project, do not introduce a traditional backend without explicit approval; treat external APIs as intentional integrations.
- **Backblaze B2:** Use as independent backup/recovery storage where the project has approved it.

Provider capabilities, prices, quotas, and policies are time-sensitive. Verify them from current authoritative sources before relying on them.

### 4. Pass the release gate

Require:

- clean, reproducible production build;
- relevant unit, integration, type, lint, database, and security checks passed;
- real-interface regression testing completed for user-facing changes;
- migrations reviewed for compatibility, duration, locking, reversibility, and backup;
- critical security defects resolved or explicitly accepted by an authorized owner;
- production configuration validated without printing values;
- artifact contains no development-only mocks, debug settings, or credentials;
- version, cache, and service-worker identifiers are intentional.

Record exact commands and results.

### 5. Prepare preservation and rollback

- Create a fresh, scoped backup or snapshot appropriate to the affected data/configuration.
- Record the pre-release version and exact rollback artifact.
- Verify how rollback will be invoked and what it cannot reverse.
- Define rollback triggers, including security, data corruption, authentication failure, error rate, or critical journey failure.
- Plan forward-fix versus rollback for irreversible migrations.
- Preserve DNS, certificate, routing, and environment configuration before edits.

A backup name alone is not proof of recoverability; verify that it exists and is identifiable.

### 6. Deploy in controlled order

Use the project-approved deployment mechanism. A typical safe order is:

1. confirm target again;
2. place backward-compatible data changes first where required;
3. deploy server/API and background components in dependency-safe order;
4. deploy the client/static artifact;
5. update routes, DNS, or traffic only when included in scope;
6. monitor immediate health signals;
7. remove temporary maintenance measures only after validation.

Do not make opportunistic infrastructure or dependency changes during release.

### 7. Perform immediate smoke checks

Check:

- production URL, TLS, routing, and primary assets;
- correct release/version marker where available;
- application boot without console-breaking errors;
- health/API responses and database/storage reachability;
- authentication and one non-destructive critical journey;
- background job or integration health where changed;
- absence of obvious secret, stack-trace, or debug leakage.

If a rollback trigger is met, stop rollout and execute the prepared recovery plan.

### 8. Perform live acceptance

Using the authorized production interface/profile, verify:

- critical anonymous and authenticated journeys;
- relevant user and administrative permissions;
- database and storage behavior;
- forms, validation, uploads, and error recovery;
- representative desktop and mobile layouts;
- slow/interrupted network behavior where relevant;
- PWA install/launch, service-worker activation, cache invalidation, and update path;
- logs and health indicators for the released paths.

Use disposable production test data only when permitted, and clean it up safely.

### 9. Observe and close

- Monitor the defined post-release window or available health evidence.
- Compare behavior and resource usage with the baseline.
- Record errors, user impact, cost anomalies, and mitigations.
- Remove temporary artifacts, test accounts/data, or elevated access only when safe and within scope.
- Update current version and mark the previous version historical.
- If verification is incomplete, label the release **DEPLOYED — NOT FULLY VERIFIED**, not complete.

## Rollback procedure

1. State the failed acceptance criterion and evidence.
2. Stop further rollout.
3. Protect new data generated after release.
4. Restore the previous compatible application/configuration version.
5. Reverse only migrations that are proven safe to reverse.
6. re-check routing, authentication, data access, critical journeys, and logs.
7. Record what was restored, what remains changed, and any data reconciliation needed.

Never hide a failed release by deleting evidence or recreating the environment.

## Acceptance checklist

- [ ] Scope, immutable source/version, and exact target were verified.
- [ ] Existing resources and configuration were audited before changes.
- [ ] Provider plan, quota, region, and cost implications were checked.
- [ ] Build, relevant tests, security, and interface checks passed.
- [ ] Secrets were excluded and configured privately.
- [ ] Fresh preservation and usable rollback instructions exist.
- [ ] Deployment completed through the approved mechanism.
- [ ] Production URL and critical live paths passed.
- [ ] Database, storage, roles, mobile, and PWA behavior passed where relevant.
- [ ] Monitoring shows no release-blocking regression within the observed window.
- [ ] Current version, evidence date, limitations, and rollback state are documented.

## Handoff

Include:

- requested release and exact version deployed;
- provider, project/service, environment, region, and production URL;
- existing resources reused and any resource changes;
- tests and release gates with exact results;
- backup/rollback identifier without secret data;
- deployment start/end time and observed monitoring window;
- live journeys verified and evidence;
- cost/tier and usage implications;
- status: **VERIFIED**, **PARTIAL**, **NOT VERIFIED**, **DEFECT FOUND**, or **ROLLED BACK**;
- unresolved issues, user impact, and next action.
