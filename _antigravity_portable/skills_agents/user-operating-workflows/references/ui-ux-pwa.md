# TWOMN UI, UX, and PWA Standard

**Version:** 1.0  
**Classification:** Skill / Standard Operating Procedure  
**Applies to:** User-facing web applications, responsive interfaces, and progressive web applications

## Purpose

Create interfaces that are understandable to non-technical users, work from mobile upward, remain useful on modest devices and weak networks, and feel intentional rather than like a desktop page compressed onto a phone.

## Required inputs

- product purpose and primary user groups;
- prioritized user journeys and business outcomes;
- supported devices, browsers, viewport ranges, and input methods;
- content, field rules, roles, and administrative requirements;
- brand assets and approved visual direction;
- accessibility target and known assistive-technology needs;
- network and offline expectations;
- PWA scope, installability requirements, and update policy;
- performance, hosting, storage, and service-tier constraints;
- Nigerian/African audience, language, currency, date, address, cultural, or market requirements;
- current application and baseline screenshots or recordings, if an existing product.

Mark missing or assumed inputs as **NOT VERIFIED**.

## Product principles

- **Novice-first:** Ordinary tasks must not require command-line, code, database, cloud-console, or server knowledge.
- **Mobile-first:** Design the smallest supported experience first, then enhance for larger screens.
- **Native-app-like where useful:** Use coherent navigation, installability, feedback, and transitions without imitating native patterns that harm web usability.
- **Progressive enhancement:** Core tasks must remain usable on modest hardware; visual extras may scale up.
- **Low connectivity:** Preserve work, explain network state, retry safely, and avoid unnecessary bandwidth.
- **Accessible by design:** Semantics, keyboard use, focus, labels, errors, contrast, zoom, motion, and touch behavior are requirements, not finishing touches.
- **No-code administration:** Normal content and configuration operations should be available through clear controls when an admin interface exists.
- **Authentic localization:** Represent Nigerian and African users and settings contemporarily and specifically; avoid generic stereotypes.

## Procedure

### 1. Define journeys and states

For each priority journey, document:

- actor and permission level;
- trigger and intended outcome;
- minimum information needed;
- steps and decision points;
- success confirmation;
- loading, empty, validation, error, offline, expired-session, and permission-denied states;
- recovery path;
- analytics or operational signals, if approved.

Prioritize task completion over decorative complexity.

### 2. Establish information architecture

- Group content according to user tasks, not internal database structure.
- Keep navigation labels plain and consistent.
- Minimize nested navigation and unexpected context changes.
- Make the current location and next action clear.
- Use bottom navigation, drawers, tabs, breadcrumbs, or sidebars only where they fit the content and device.
- Keep destructive and high-impact actions distinct and confirm them appropriately.
- Expose advanced or owner-only configuration separately from everyday controls.

### 3. Design mobile first

Start with touch and narrow layouts:

- prioritize one primary action per state;
- use readable type and comfortable touch targets;
- keep important actions within practical reach;
- avoid hover-only controls;
- prevent horizontal scrolling except for intentionally scrollable content;
- convert wide tables into cards, stacked rows, priority columns, or controlled horizontal regions;
- use appropriate mobile keyboards, input modes, autofill, and clear validation;
- ensure dialogs, drawers, menus, and virtual keyboards do not trap or obscure users.

Enhance larger screens with additional context and efficiency, not an unrelated product model.

### 4. Build a coherent visual system

Define and apply:

- spacing and layout scale;
- type hierarchy and line length;
- color roles and contrast;
- component states;
- icon meaning and text alternatives;
- image ratios and responsive behavior;
- elevation, borders, and motion;
- content density for public, user, and administrative surfaces.

Do not encode meaning with color alone. Avoid decorative effects that impair clarity or weak-device performance.

### 5. Implement accessible interaction

- Use semantic controls before custom widgets.
- Ensure every control has an accessible name and usable focus state.
- Maintain logical keyboard and reading order.
- Associate instructions and errors with the relevant field.
- Move focus deliberately after dialogs, route changes, and errors.
- Provide skip/navigation aids where appropriate.
- Respect user text scaling, zoom, reduced-motion, and contrast needs.
- Make timeouts, authentication loss, and irreversible actions understandable.
- Test with keyboard and at least the project-approved assistive technology where practical.

### 6. Design complete system feedback

Provide explicit:

- initial loading and background refresh states;
- skeletons or progress indicators only when they aid understanding;
- empty states with a meaningful next action;
- field-level and summary validation;
- safe duplicate-submit prevention;
- success confirmation proportional to the action;
- actionable errors without secret or implementation leakage;
- offline, reconnecting, queued, synced, and conflict states where applicable.

Never discard entered content merely because a request failed.

### 7. Define connectivity behavior

Classify every important feature:

| Feature | Fully offline | Partially offline | Online only | Queue/retry behavior | User message |
|---|---|---|---|---|---|
| Name the journey | Yes/No | Exact limitation | Reason | Safe behavior | Plain-language state |

- Cache only appropriate assets and data.
- Do not imply cloud sync while changes remain local or queued.
- Make retries idempotent where feasible.
- Bound cache/storage growth and define invalidation.
- Avoid background behavior that creates unexpected reads, writes, bandwidth, or cost.

### 8. Implement PWA behavior

Where a PWA is appropriate:

- provide a valid manifest, icons, theme presentation, and install experience;
- serve securely and ensure routes work when launched independently;
- define the offline shell and its precise limitations;
- version caches and remove obsolete entries safely;
- avoid caching authenticated or sensitive responses without a reviewed policy;
- ensure service-worker updates do not strand users on stale code;
- communicate when refresh/restart is required;
- test first install, repeat visit, update, offline launch, reconnect, sign-out, and cache clearing;
- confirm deep links and browser back/forward behavior.

PWA support is not complete merely because a manifest or service worker exists.

### 9. Localize responsibly

For Nigerian or African products:

- use the requested variety of English or local language consistently;
- verify names, places, currency, dates, phone/address patterns, and regulatory wording;
- use modern, context-appropriate homes, fashion, workplaces, and customer behavior;
- validate copy and imagery with people familiar with the target context;
- distinguish Nigeria-specific behavior from continent-wide assumptions.

Do not invent current prices, laws, public information, or cultural claims; verify time-sensitive facts.

### 10. Test the real interface

Test representative desktop and mobile layouts through a real supported browser:

- all priority journeys and roles;
- portrait and landscape where relevant;
- keyboard-only operation;
- zoom and long-content behavior;
- slow, interrupted, and offline connections;
- form errors and server failures;
- install, launch, cache, and update behavior;
- browser console and network failures;
- modest-device performance;
- authenticated behavior using an authorized profile.

Capture dated screenshots or recordings for material visual acceptance. Automated checks complement but do not replace human-visible inspection.

## Acceptance checklist

- [ ] Priority journeys are understandable to a novice without technical tools.
- [ ] Mobile is a designed experience, not a shrunk desktop layout.
- [ ] Desktop gains useful space without breaking journey consistency.
- [ ] Loading, empty, error, validation, offline, and permission states are complete.
- [ ] Keyboard, focus, labeling, contrast, zoom, and motion behavior were checked.
- [ ] Admins can manage normal content/settings without code where required.
- [ ] Offline/partial/online-only boundaries are documented and truthful.
- [ ] PWA install, launch, update, reconnect, and cache behavior passed where applicable.
- [ ] Low-end device, low-bandwidth, console, and network behavior were examined.
- [ ] Nigerian/African localization is specific, contemporary, and verified where applicable.
- [ ] Screenshots or other real-interface evidence support the outcome.

## Handoff

Include:

- user journeys changed;
- components, routes, assets, manifest, and service-worker files changed;
- supported viewports/browsers tested;
- accessibility and connectivity checks performed;
- PWA cache/version/update behavior;
- screenshots or recordings;
- performance and service-cost impact;
- verified localization decisions;
- known limitations and **NOT VERIFIED** items;
- rollback instructions and next recommended improvement.

