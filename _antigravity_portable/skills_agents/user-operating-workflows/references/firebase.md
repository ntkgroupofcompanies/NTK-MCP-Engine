# Firebase Infrastructure Registry

## Record metadata

- **Profile entry version:** 1.0
- **Classification:** INFRASTRUCTURE STATE AND GOVERNANCE
- **Provider:** Firebase
- **Record status:** Governance recorded; live inventory absent
- **Current live-state status:** **NOT VERIFIED**
- **Latest verification date:** **NOT VERIFIED**
- **Evidence:** TWOMN Master Profile only

## Registry

| Field | Recorded value |
|---|---|
| Purpose | Firebase use where appropriate; project-specific purpose not supplied in Master Profile |
| Account, organization, or billing owner | Not supplied in Master Profile |
| Canonical Firebase project | **NOT VERIFIED** |
| Project IDs and aliases | Not supplied in Master Profile |
| Linked applications/projects | Not supplied in Master Profile |
| Environments | **NOT VERIFIED** |
| Active Firebase products | **NOT VERIFIED** |
| Firestore database and region | **NOT VERIFIED** |
| Authentication configuration | **NOT VERIFIED** |
| Storage configuration | **NOT VERIFIED** |
| Hosting sites and production URLs | **NOT VERIFIED** |
| Billing plan | **NOT VERIFIED** |
| Current usage and quotas | **NOT VERIFIED** |
| Critical resources | **NOT VERIFIED** |
| Security rules and access model | **NOT VERIFIED** |
| Current blockers | Not supplied in Master Profile |
| Relevant reports | Not supplied in Master Profile |

## Durable governance

- Prefer the Firebase Spark/free tier where feasible.
- Actively control Firestore reads and writes, bandwidth, storage, authentication, and API usage.
- Avoid designs that unexpectedly require paid services.
- Before creating a Firebase project, database, storage bucket, hosting site, or related resource, discover existing resources, identify the canonical one, inspect its configuration, and determine whether repair or reuse is practical.
- Do not recreate working infrastructure merely to standardize it.

These are governance preferences, not claims about the current plan, quota, product configuration, or deployment.

## Security and secrets

Verify authentication, authorization, Firestore rules, Storage rules, administrative access, exposed endpoints, and data privacy before release. This portable record may contain public configuration identifiers only when intentionally documented; it must never contain private keys, service-account credentials, passwords, tokens, recovery codes, or other secret values.

## Verification protocol

1. Open the current Firebase console or use read-only project tooling with the correct account.
2. Inventory organizations, projects, aliases, environments, regions, enabled products, hosting sites, databases, buckets, functions, extensions, APIs, and billing links.
3. Identify the canonical resource for each linked project before proposing creation.
4. Inspect current billing tier, usage dashboards, quotas, Firestore read/write patterns, storage, bandwidth, authentication usage, and API consumption.
5. Review deployed security rules, IAM, service accounts, authorized domains, and administrative access without exporting credentials.
6. Test the relevant production application and record dated evidence; localhost is not production verification.
7. Classify facts as current, previous, planned, experimental, or not verified.

## Update protocol

Current console and production evidence outrank this file. After a verified change, record the exact resource names, regions, plan, linked projects, architecture, security posture, cost constraints, production endpoints, verification date, evidence, blockers, and next actions. Mark superseded state as historical when useful. Never record secret values.

