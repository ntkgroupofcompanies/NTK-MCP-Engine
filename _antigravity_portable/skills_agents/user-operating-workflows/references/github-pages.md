# GitHub Pages Infrastructure Registry

## Record metadata

- **Profile entry version:** 1.0
- **Classification:** INFRASTRUCTURE STATE AND GOVERNANCE
- **Provider:** GitHub Pages
- **Record status:** Pages-only boundary recorded; live inventory absent
- **Current live-state status:** **NOT VERIFIED**
- **Latest verification date:** **NOT VERIFIED**
- **Evidence:** TWOMN Master Profile only

## Registry

| Field | Recorded value |
|---|---|
| Intended use | Static hosting for projects explicitly designated GitHub Pages-only |
| GitHub account or organization | Not supplied in Master Profile |
| Canonical repositories | **NOT VERIFIED** |
| Projects designated Pages-only | Not supplied in Master Profile |
| Publishing branches or Actions workflows | **NOT VERIFIED** |
| Custom domains and production URLs | **NOT VERIFIED** |
| DNS and TLS state | **NOT VERIFIED** |
| Build framework and artifact path | **NOT VERIFIED** |
| External API integrations | **NOT VERIFIED** |
| Current architecture | **NOT VERIFIED** |
| Critical resources and rollback path | **NOT VERIFIED** |
| Security and administrative access | **NOT VERIFIED** |
| Usage and cost | **NOT VERIFIED** |
| Current blockers | Not supplied in Master Profile |
| Relevant reports | Not supplied in Master Profile |

## Durable governance

- Apply the Pages-only constraint only after a project has been explicitly designated GitHub Pages-only.
- For such a project, do not introduce a traditional backend without explicit approval.
- Maximize appropriate client-side functionality.
- Add external APIs only as intentionally approved integrations.
- Inspect existing repositories, Pages settings, Actions workflows, branches, domains, and DNS before creating or replacing resources.
- Avoid duplicate repositories, domains, and deployment workflows.

This is a conditional architecture rule. The Master Profile does not identify which current projects, if any, are Pages-only.

## Security and secrets

Treat every browser-delivered value as public. Never embed private keys, server credentials, privileged API tokens, passwords, or secret environment values in client code, static artifacts, repository history, Pages settings, or this profile. Review repository visibility, Actions permissions, third-party integrations, branch protection, dependency risks, custom-domain control, and data privacy.

## Verification protocol

1. Confirm that the project is explicitly designated GitHub Pages-only.
2. Inspect the correct account or organization and inventory repositories with Pages enabled.
3. Record the canonical repository, publishing source, Actions workflow, build artifact, custom domain, DNS, TLS, and production URL.
4. Inspect client-side storage, authentication assumptions, forms, APIs, and third-party integrations for compatibility with static hosting.
5. Verify that no secret is emitted into source, Actions logs, or built artifacts.
6. Test the live Pages deployment, routing, refresh behavior, assets, mobile layout, console, network failures, and rollback route.
7. Record dated evidence and classify state as current, previous, planned, experimental, or not verified.

## Update protocol

Current repository, Pages settings, workflow runs, DNS, and live-site evidence outrank this file. Record linked projects, repository and branch, workflow, build path, domains, external integrations, architecture, security posture, costs, verification date, evidence, blockers, and next actions. Treat any backend proposal as a decision requiring explicit approval, and never record secrets.
