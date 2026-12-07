# AlwaysData Infrastructure Registry

## Record metadata

- **Profile entry version:** 1.0
- **Classification:** INFRASTRUCTURE STATE AND GOVERNANCE
- **Provider:** AlwaysData
- **Record status:** Cost preference recorded; live inventory absent
- **Current live-state status:** **NOT VERIFIED**
- **Latest verification date:** **NOT VERIFIED**
- **Evidence:** TWOMN Master Profile only

## Registry

| Field | Recorded value |
|---|---|
| Intended use | Hosting where the free tier is sufficient; a small paid plan may be acceptable when justified |
| Account and subscription | Not supplied in Master Profile |
| Current plan | **NOT VERIFIED** |
| Sites and linked projects | **NOT VERIFIED** |
| Domains and production URLs | **NOT VERIFIED** |
| Runtime, database, storage, and process capabilities | **NOT VERIFIED** |
| Region and environment mapping | **NOT VERIFIED** |
| Deployment method | **NOT VERIFIED** |
| Current architecture | **NOT VERIFIED** |
| Critical resources and backups | **NOT VERIFIED** |
| Security and administrative access | **NOT VERIFIED** |
| Usage, quotas, and recurring cost | **NOT VERIFIED** |
| Current blockers | Not supplied in Master Profile |
| Relevant reports | Not supplied in Master Profile |

## Durable governance

- Prefer the AlwaysData free tier when it is sufficient.
- A small paid plan is acceptable only when the benefit and project requirement justify it.
- Inspect existing sites, databases, storage, domains, processes, and plan capabilities before creating new resources.
- Prefer repair and reuse of canonical resources where practical.
- Match application architecture to verified plan capabilities and limits.
- Consider security, operational burden, scalability, data recovery, and recurring cost before upgrade.

These preferences do not confirm that an account, plan, site, database, or deployment currently exists.

## Security and secrets

Review administrative roles, MFA where available, SSH and deployment access, file and database permissions, environment-variable handling, TLS, backups, logs, exposed endpoints, and application authorization. Never place passwords, tokens, API keys, database credentials, private SSH keys, or recovery codes in this portable record.

## Verification protocol

1. Inspect the correct AlwaysData account and its exact current plan.
2. Inventory sites, domains, runtimes, databases, storage, processes, cron jobs, SSH access, certificates, logs, backups, and deployment integrations.
3. Map resources to projects and identify canonical deployments before proposing creation.
4. Verify current quotas, consumption, free-tier eligibility, restrictions, and upgrade price from the live account.
5. Inspect security, secret storage, file ownership, database access, backups, and administrative access without revealing credentials.
6. Test relevant production paths and record dated evidence.
7. Classify every fact as current, previous, planned, experimental, or not verified.

## Update protocol

Current account and live-deployment evidence outrank this file. Record the verified plan, resource names, domains, linked projects, runtime and database versions, architecture, deployment method, quotas, costs, backups, security posture, verification date, evidence, blockers, and next actions. Mark replaced plans or architectures as historical and exclude all secret values.

