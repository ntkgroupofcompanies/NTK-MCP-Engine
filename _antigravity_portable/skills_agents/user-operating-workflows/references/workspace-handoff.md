<!-- NTK-CONSOLIDATED-2026-11-02 -->
> Current authority: [consolidated master v1.0](master-operating-standard.md),
> sections 2, 6–7 and 18–19. Latest task instructions and owner-approved project
> decisions define requirements; evidence defines state. Older details below apply
> only where compatible. No mandatory agent switching or automatic synchronization.
> Reuse existing continuity; fallback docs/handoff/{CURRENT_STATE,DECISIONS,TASKS,
> NEXT_AGENT}.md. EGM artifact directory: WORKING/EGM. SOFTWARE contains distribution
> outputs at the packaging milestone, not source or caches. Create folders only as needed.

# NTK Workspace and ChatGPT Handoff Standard

Apply automatically to development tasks, supplied project paths, source packages, ZIPs, references, and handoffs. Use the current project's equivalent operational folders when suitable. This is a logical arrangement around the application, not permission to relocate its source or create empty scaffolding.

## Discover and preserve

- Inspect the root, existing control documents and continuity system, Git branch/HEAD/worktree/ignored files and relevant remotes, current source, operational folders, and current handoff/release before changing anything. A path alone calls for discovery first.
- Latest task instructions and owner-approved project decisions define scope and requirements, followed by the consolidated standard and history. Verified current evidence identifies actual source/runtime state; it does not approve requirements or grant release authority. Preserve project-specific exceptions and authorized baselines.
- Preserve valid partial work and application architecture. Do not revive archived behavior, reset to old ZIPs, run destructive Git cleanup, or reorganize source merely to match a template.
- Before cleanup classify material as CANONICAL, ACTIVE WORKING, INPUT, REFERENCE, HANDOFF, RELEASE, DEPLOYMENT, ARCHIVE, ROLLBACK, or SAFE-TO-DELETE. Investigate uncertain files; preserve important rollback history. Report substantial archival/deletion actions.

## Operational locations

| Purpose | Preferred location | Rule |
| --- | --- | --- |
| NTK input | `FILES/INPUT_FROM_NTK/` | Inspect `FILES/` first when NTK refers to downloaded/supplied files. |
| ChatGPT input | `FILES/INPUT_FROM_CHATGPT/` | Not canonical code unless explicitly authorized. |
| References | `FILES/REFERENCES/` | Designs, PDFs, images, datasets and examples. |
| NTK deliverables | `FILES/OUTPUTS_FOR_NTK/` | Files NTK will review, copy or use elsewhere. |
| Active operational work | `WORKING/` or `WORKING/CURRENT/` | Scratch, conversions, staging, analysis; integrate authoritative code into real source. |
| Current QA evidence | `WORKING/EVIDENCE/` | Keep logs/screenshots out of the project root. |
| Temporary work | `WORKING/TEMP/` | Clean confirmed disposable extracts/builds when safe. |
| One current review handoff | `HANDOFF_TO_CHATGPT/CURRENT/` | One clearly identified canonical package; no competing latest ZIPs. |
| Received review packages | `HANDOFF_TO_CHATGPT/INPUT_PACKAGES/` | Keep provenance and baseline identity. |
| Package receipts | `HANDOFF_TO_CHATGPT/RECEIPTS/` | Hashes and verification/acceptance evidence. |
| Superseded handoffs | `HANDOFF_TO_CHATGPT/SUPERSEDED_HANDOFFS/` | Archive replaced packages; preserve history. |
| Historical material | `ARCHIVE/` | Optional HANDOFFS, RELEASES, EVIDENCE, LEGACY subdivisions. Never active by default. |
| Formal release artifacts | `RELEASE/` | Only when formal release management is useful. |
| Manual upload payload | `DEPLOY_MANUAL/READY_TO_UPLOAD/` | Only when manual deployment/package preparation is requested. Exact upload contents only. |

Create only useful folders. Keep legitimate `src`, `app`, `public`, `resources`, `database`, `packages`, frontend/backend, engine and similar application areas where the architecture expects them. WEBSITE, ENGINE, TOOLS, QA, STAGING and ROLLBACK are optional project-specific choices. Preserve established equivalent names and project-specific packaging contracts.

## Review continuity and packaging

- Use the existing repository state/decision/task documentation rather than creating competing summaries. Another agent should identify current source, work, inputs, superseded material, review package, release, deployment and temporary material quickly.
- A normal review handoff includes appropriate source/review ZIP, implementation/changed-file summary, exact test results, browser/UI QA, relevant security/migration notes, known issues, version/commit and uncommitted state, checksum and useful evidence. Scale the contents to the milestone and existing project contract.
- Use truthful status names, for example `NTK-Project-Milestone-REVIEW_UNCOMMITTED_YYYYMMDD-HHMM.zip`. Do not call unverified work FINAL, COMPLETE, READY FOR RELEASE or PRODUCTION VERIFIED.
- Establish the authoritative input using NTK's instruction, repository state, version/manifest, checksums and supporting dates. Never silently merge old input into new source.
- Extract packages to a working/temp area. For important ZIPs verify safe paths, successful extraction, expected files, excluded secrets, checksum where appropriate, and correspondence to the reported source state. Remove confirmed disposable extraction trees after validation.
- Preserve the ChatGPT/local-agent review loop: receive inputs, inspect actual source, implement/run/test/visually verify/fix/retest, document, prepare one current review handoff, then independent review. Do not make NTK reconstruct history.

## Manual deployment and authorization

- Do not prepare a production deployment package or perform deployment unless NTK explicitly authorizes the relevant action. A request for exact manual upload files authorizes preparation, not execution.
- Put only actual upload contents in `DEPLOY_MANUAL/READY_TO_UPLOAD/`. Keep development trees, Git history, evidence, screenshots, review ZIPs, notes and unrelated docs outside it.
- When useful place `DEPLOY_MANIFEST.md`, `DEPLOY_INSTRUCTIONS.md`, and `SHA256SUMS.txt` beside READY_TO_UPLOAD. Identify verified source/artifact and exact upload destination and steps.
- Development, review, release and deployment artifacts have different purposes. No public deployment, production push, DNS/billing/plan change, paid API activation, production integration, credential change, or live-money activation without explicit scope authorization.
- Exclude secrets and personal/runtime data from review/deployment packages. A genuinely necessary secret-bearing deployment mechanism still requires explicit authorization; keep secrets out of portable profiles and ordinary evidence.

## Completion

Complete coherent milestones. Run checks appropriate to the project without weakening them, visually test relevant desktop/tablet/mobile screens and themes, and fix/retest failures. Compilation alone is not success. Mark unavailable checks NOT TESTED, incomplete evidence PARTIAL, and production verified only after authorized deployment plus actual live verification.

Record Environment / Agent / Model / Reasoning Level / Reason for material tool selection using verified availability; retain cost-efficient routing and escalate for risk. Report outcome, checks, evidence, limitations, risks, package locations and next action concisely. Inspect root cleanliness at substantial handoff; keep one obvious current state without moving valid source or deleting ambiguous material.

Full supplied standard: `C:/Users/NTK/NTK-AI-PROFILE/00-MASTER/NTK-MASTER-AGENT-MEMORY-WORKSPACE-HANDOFF-v1.0.md`. The local absolute path is a machine reference; this reference remains usable on other machines without that path.
