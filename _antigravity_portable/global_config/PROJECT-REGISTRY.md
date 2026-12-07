# Project Registry & Context Governance

## Project Record Schema
Every substantial project entry maintains the following properties:
- Project Name: Identifier.
- Category: Software / Creative / Business.
- Purpose: Core user problem and objective.
- Status: Active / In Development / Maintenance / Obsolete.
- Version: Version number with release status (Current, Previous, Planned, Experimental).
- Technology Stack: Runtime, frameworks, and tools.
- Hosting Environment: Target platform and infrastructure providers.
- Repository & Workspace: Source location.
- Production URL: Authoritative endpoint.
- Architecture: Component overview and data flows.
- Critical Resources: Databases, buckets, auth services, DNS.
- Constraints: Hardware, cost, and platform limitations.
- Decisions & Blockers: Architectural records and current obstacles.
- Latest Verification Date: Most recent live test record.

## Project Groups

### Software & Infrastructure
1. NTK Note
   - Category: Personal Knowledge & Note Management.
   - Core Principles: Mobile-first, native-feel PWA, offline resilience, low-cost persistence.
2. NTKLLMAPI
   - Category: API Gateway & Model Router.
   - Architecture: Task-based dynamic routing (`ntkllmapi/ntk-auto`) balancing capability, latency, context length, and price. Docker containerization acceptable.
3. OpenCode & OpenCode Agentic Studio
   - Category: Developer Environment & Agentic Studio.
   - Core Focus: Primary cost/token-efficient development environment, agent hierarchies, command workflows, MCP integrations, repository navigation, scaffolding, and token-conserving routine implementation.
4. AcadeXus
   - Category: Academic & Educational Platform.
   - Environment: Native local development environment without Docker; native database installations.
5. PREA Enterprise
   - Category: Enterprise Business Administration.
   - Requirements: Novice-first admin dashboard, role-based access controls, granular permissions.
6. Premium QR Service
   - Category: Digital Utility & Dynamic Routing.

### Creative & Media
1. PREA BEAUTY: Commercial beauty and lifestyle branding.
2. Banner & Advertising Projects: Commercial display assets with distinct creative variations.
3. Clothing & Fashion Designs: Authentic visual apparel concepts.
4. The Adventures of Ekute-Ile: Narrative cultural storytelling and literature.
5. Audio-to-Book Initiatives: Structural adaptation of spoken narrative into literature.
6. Music & Video Projects: Culturally authentic audio and beat-synced visual productions.

### Business & Media
1. The Wayout Media Network: Network brand governance and media infrastructure.
2. Intellectual Property & Commercialization: Rights management and business strategy.

## Version Governance & Decision Log
- Lifecycle States: Current, Previous, Planned, Experimental, Obsolete.
- Update Protocol: When a verified deployment occurs, update the Current state, retain the prior state as History, and record the date and evidence.
- Decision Records: Record the decision, date, alternatives considered, chosen option, and rationale. Settled decisions remain binding unless new requirements emerge.
