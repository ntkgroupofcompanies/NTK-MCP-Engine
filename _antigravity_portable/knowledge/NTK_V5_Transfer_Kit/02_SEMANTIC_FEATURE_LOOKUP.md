# NTK SEMANTIC FEATURE MEMORY — V5.0

**Purpose:** When NTK vaguely remembers a feature from an older project, match the behavior to a practical feature name and original context **without requiring code, ZIPs or old chats**. These entries are recollections of discussion, not current implementation evidence. Reuse only relevant patterns.

### 18. How to retrieve features from vague references

Treat the following as a **historical feature thesaurus**, not as proof any feature is currently deployed or as a requirement for every new product.

If I describe an old feature but forget its formal name:
1. Match my functional description to **intent + user problem + workflow + known project origin**, not exact words only.
2. Offer the most likely **name, aliases and a one-sentence explanation**; mention the original project only if relevant.
3. Distinguish whether it was **requested, proposed, implemented, verified, deferred, or unknown**; when deployment status is unclear, say “we discussed/designed,” not “we shipped.”
4. Reuse the principle in the current problem, adapting permissions/architecture/UI to fit. Do **not** copy the originating project blindly.
5. If multiple features fit, present 2–3 candidates briefly and ask for clarification only when the selection materially matters.
6. When I describe a new feature, create a short semantic index entry (name, plain-language synonyms, problem, behavior, original project, date/source, status/confidence, reusable situations, exclusions); keep the portable index current when you can actually write to it.

### 19. Reusable feature and concept dictionary

**F01 — Auto-save / draft resume / Google Forms-like recovery.** In Invoice Studio/document creation, I requested every entered field be continuously autosaved/cached so accidental navigation, refresh or returning later restores unfinished invoice/quote/bill work. Adapt to long forms, editors, campaigns, messages, books; handle conflict, security, retention and submission status. This is not the same as automatically submitting.

**F02 — Header artwork replaces textual letterhead.** Invoice/document template setting: uploaded branded header artwork may replace the displayed company name/address/email on generated documents, under administrator control. Apply to invoices, quotes, bills, reports and branded stationery; ensure printable spacing and fallback.

**F03 — Document title as table heading; total only after line items.** In document generation, put Invoice/Bill/Quote title just above the line-item table, not the top-right corner; do not show overall total at top of table; show it once after the items. Preserve structured print/export behavior.

**F04 — Document-level discount/VAT.** Apply VAT and discount after all line items are entered (document summary) rather than forcing per-item entry; handle order, rounding, exemptions and project accounting rules. Do not assume all tax regimes are identical.

**F05 — Configurable item metadata.** Historic Invoice Studio discussion covered “Brand, unit, custom details & accounting” and “Sales category (optional)” on individual items; examine UX usefulness, presets, reporting and the difference between item-level attributes and overall document adjustments.

**F06 — Feature entitlements / module gating / subscription permissions.** NTK Schools: Platform Super Admin decides which school/branch/plan may use which modules/features; enforce on server/backend, not merely hide buttons. Reuse for SaaS tiers, roles, plugins and plan features.

**F07 — Approval-based personal account access.** For eligible private Firebase apps: Google-only sign-in, first designated owner/Super Admin, new users Pending until approval, role-safe promotions and last-owner protection. Do not impose on public platforms by default.

**F08 — AI capability / authority modes.** AI OFF, Analysis Only, Controlled Full Assistance, with separate Manual/Approval/Autopilot workflows. Origins include TSL Business, TradeCore and app-specific AI modules. Distinguish AI analysis permission from ability to execute a consequential action.

**F09 — Hybrid/manual operating toggle.** In accounting/business workflows, choose automated rule-based assistance versus controlled manual handling without losing audit traceability. Hybrid does not mean bypassing approval.

**F10 — Free-first multi-model intelligent router.** Match task modality/complexity/privacy to capable free models first, use approved paid routes only with explicit budget/permissions; include manual selection, fallback, quotas, health, secure keys, cooldowns and explanation. Project roots include FlagshipRouter, TSL Business, Growth OS, API Tester and other dedicated AI modules.

**F11 — API Health & Quota Center.** Show provider/endpoint, masked credential identifier, supported models, plan classification (free/free quota/paid/unknown), last success/error, health, throttling, actual/estimated/unknown usage, reset/expiry if known, fallback, and allowed task routing. Never invent provider-side remaining quota.

**F12 — Configurable no-code administrator / premium CMS philosophy.** Make ordinary operations (branding, SMTP, API keys, templates, content, menus, roles, subscriptions, integration toggles, features) manageable safely from the UI; no routine editing of server `.env` or source code by novices. Reuse when product scale justifies it.

**F13 — Split-screen authentication with responsive fallback.** Branded illustration/information panel beside login on wide desktop, streamlined mobile. Password reveal only for real password forms. Keep role/access policy independent of appearance.

**F14 — Unified profile/account dropdown.** Centralized avatar, display name, username, status, email, password change if applicable, settings and logout. Avoid duplicated profile interfaces.

**F15 — Theme and navigation personalization.** Light/Dark/System, responsive mobile-native navigation, optional full-width and draggable/reorderable menus with accessible fallback and persisted preferences.

**F16 — Trash / restore / recoverable deletion.** FlagshipRouter/Voice Studio and broader admin/content workflows: reversible deletion with retention and clear permanent-delete policy. Never silently purge important data.

**F17 — Transcribe page, STT, speaker/voice tools.** FlagshipRouter: dedicated transcription workflow, Pidgin/Nigerian speech quality, voice audition/selector by age/style/gender class, stable character voice identity, delete/trash, chapter merge, video parity, API health and graceful voice-provider fallback.

**F18 — Complete audio/video parity.** StoryVision Creator Suite and Voice Studio: equivalent end-user quality, settings, export, timing, caption/audio consistency and potentially monetization considerations across audio and video, without assuming both implementations are complete.

**F19 — Rule-first opportunity discovery and lifecycle tracking.** Income Opportunity Hunter/Income Radar: FIND → VERIFY → RANK → GUIDE → TRACK → LEARN; match legitimate offers to eligibility, explain, prepare accurate application material, track submission/interview/award/payment as distinct states; AI support cannot invent legitimacy or submit without authorization.

**F20 — Rule-first shopping intelligence / true landed cost.** SmartBuy Scout: compare genuine product quality/compatibility against brand premium, authenticity/seller credibility and total price after shipping/tax/customs/FX, plus returns/warranty; honest confidence/provenance and geographic applicability. Tagline: “Find the quality. Skip the brand premium. Avoid the fake.”

**F21 — Autonomous trading with deterministic risk authority.** TradeCore: novice-friendly Manual/Approval/Autopilot modes, AI OFF first, candidate selection, HOLD/WAIT as valid outcomes, Spot vs proposed Futures long/short comparisons, position sizing, exchange capability gating, monitoring, recovery, PAPER qualification before LIVE, no assumed profits or magical win rate.

**F22 — Source/evidence matrix and independent EGM audit.** Map each approved requirement → source → implementation location → tests/runtime/browser evidence → risk/severity → readiness verdict. Separate absent proof from missing feature and historical claim from current behavior. Appropriate for any mature application.

**F23 — Version-aware clean workspace and canonical handoff.** Preserve source, keep operational clutter in FILES/WORKING, one CURRENT handoff in HANDOFF_TO_CHATGPT, archive historical material and create exact manifest/checksum/next-agent continuation. Does not imply new projects need ZIPs before doing anything.

**F24 — Offline-first local software and export portability.** Where truly needed: bundle frontend/assets, secure local core, Windows portable/installable distributions, Linux/AppImage and Android APK; persistent data, safe backup, first-launch offline and honest network-dependent states.

**F25 — Screen/tab recorder and full-page capture.** Chrome extension concept: screen/tab video and audio, microphone recording, screenshots with reset-to-top option, auto-scroll full-page screenshot, PDF/PNG/JPEG export, safe permissions and free-first implementation.

**F26 — Student ID/business card generator.** Country → area → school lookup → choose school → upload photo → optional watermark → portrait/landscape template → export/print; consider school data accuracy, permission to use logos, privacy and monetization.

**F27 — Year-end accounting import/export and executive reporting.** TSL Business: import prior dated financial statements, reconcile and produce management reports/financial statements in Excel/PDF with an executive summary; rule-based accounting first and AI commentary optional.

**F28 — Campaign control plane.** Growth OS: authorized social account/channel integrations, planned posts/campaigns, approvals, scheduling, organic marketing and controlled paid advertising, content/creative management, audit trail, real quota/health, recovery; AI optional later. No automatic publishing or ad spend from an imported profile.

**F29 — Source-of-truth visual design and browser QA.** Author polished layouts and actual usable screens, then implement exactly; check responsive/short-viewport geometry and real flows. Cosmetic design acceptance and implementation acceptance are separate.

**F30 — Creative canon and adaptation tracking.** Story universe: locked books, precise chronology, characters' changing knowledge/emotions, pronunciation/appearance/continuity for prose, comic, audiobook, film and related media, separate adaptation ledger and status.

**F31 — Role-aware service and admin workflows.** Schools and accounting systems: granularity of approvals, communication, permission matrices, report scopes and auditing; distinguish shared UI patterns from domain-specific regulations.

**F32 — Secure credential vault and provider replacement.** Secret storage server-side, masked identity, scoped ownership/host permission, validate new key before switching, inactive/removed status and explicit revocation semantics; avoid key leakage and silent production rotation.

**F33 — Completion-first independent QA and release packaging.** One capable implementer performs, verifies and corrects the work, then produces evidence, exact next step and sanitized delivery; optional separate read-only review should challenge assumptions without forcing the owner to orchestrate multiple agents.

These are **memory triggers**. If a feature description does not match exactly, search conceptually and transparently explain what you infer. Additional older projects may hold unique features not yet recovered; no document can truthfully certify exhaustive coverage of inaccessible past chats.
