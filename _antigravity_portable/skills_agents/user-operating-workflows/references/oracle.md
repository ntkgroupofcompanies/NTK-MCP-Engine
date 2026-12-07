# Oracle Cloud Infrastructure Registry

## Record metadata

- **Profile entry version:** 1.0
- **Classification:** INFRASTRUCTURE STATE AND GOVERNANCE
- **Provider:** Oracle Cloud Infrastructure
- **Record status:** Always Free preference recorded; live inventory absent
- **Current live-state status:** **NOT VERIFIED**
- **Latest verification date:** **NOT VERIFIED**
- **Evidence:** TWOMN Master Profile only

## Registry

| Field | Recorded value |
|---|---|
| Intended use | Cloud infrastructure where Oracle Always Free resources are practical |
| Tenancy and account | Not supplied in Master Profile |
| Home region and active regions | **NOT VERIFIED** |
| Compartments | **NOT VERIFIED** |
| Canonical compute instances | **NOT VERIFIED** |
| Shapes, OCPUs, memory, and boot volumes | **NOT VERIFIED** |
| Networks, subnets, gateways, and public IPs | **NOT VERIFIED** |
| DNS, domains, and production endpoints | **NOT VERIFIED** |
| Databases, object storage, and other resources | **NOT VERIFIED** |
| Linked projects | Not supplied in Master Profile |
| Current architecture | **NOT VERIFIED** |
| Always Free eligibility and usage | **NOT VERIFIED** |
| Security and administrative access | **NOT VERIFIED** |
| Current blockers | Not supplied in Master Profile |
| Relevant reports | Not supplied in Master Profile |

## Durable governance

- Prefer Always Free resources where practical.
- Treat scarce free resources as valuable and avoid destroying them unnecessarily.
- Before creating a server, network, database, storage resource, public IP, or other cloud component, inventory the tenancy and identify the canonical resource.
- Repair and reuse existing infrastructure where practical.
- Do not clone an entire infrastructure merely to preserve it; make a proportionate rollback plan instead.
- Technology and capacity decisions must reflect project needs, cost limits, security, and operational burden.

These rules do not establish that a tenancy, instance, region, shape, service, or free-tier allocation currently exists.

## Security and secrets

Review IAM, compartments, policies, instance access, SSH exposure, network security rules, public ports, operating-system patching, backups, logs, and data privacy. Never store tenancy secrets, API signing keys, private SSH keys, passwords, tokens, recovery codes, or console credentials in this profile.

## Verification protocol

1. Inspect the correct tenancy and record the home region before any mutation.
2. Inventory compartments, compute instances, shapes, OCPUs, memory, volumes, images, VCNs, subnets, gateways, security lists, network security groups, public IPs, DNS, databases, object storage, and budgets.
3. Confirm which resources are Always Free, currently billable, stopped, reserved, or at risk of reclamation.
4. Map resources to projects and identify canonical services before proposing new ones.
5. Inspect IAM, SSH paths, firewall exposure, backups, monitoring, and recent service health without exposing credentials.
6. Verify relevant production endpoints and services, then record dated evidence and rollback constraints.
7. Classify each item as current, previous, planned, experimental, or not verified.

## Update protocol

Current tenancy and live-service evidence outrank this profile. Record verified region, resource identifiers safe to disclose, shapes, storage, networking, linked projects, architecture, free-tier status, costs, security posture, endpoints, verification date, evidence, blockers, and next actions. Before destructive changes, create and verify a proportionate recovery path. Keep superseded state clearly historical and exclude all secrets.

