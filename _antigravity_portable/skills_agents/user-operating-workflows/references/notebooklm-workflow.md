# TWOMN NotebookLM Research Workflow

**Version:** 1.0  
**Classification:** Skill / Standard Operating Procedure  
**Primary role:** Source-grounded research, learning, and synthesis  
**Not the primary role:** Repository implementation or unsupervised coding

## Purpose

Use NotebookLM as a focused environment for understanding a curated body of sources. Work in stages so source quality, prompt limits, citations, and topic boundaries remain manageable.

## Required inputs

- precise research or learning objective;
- target audience and desired outputs;
- source candidates or a source-discovery brief;
- freshness date and applicable geography/jurisdiction;
- project-specific terminology and constraints;
- relevant NotebookLM platform adapter;
- desired source groups;
- required deliverables, such as summary, comparison, study guide, mind map, table, quiz, or audio/video overview.

Do not load the entire TWOMN Master Profile unless the research genuinely requires it. Use the relevant core profile, NotebookLM adapter, project pack, and research skill only.

## Source preparation

Before adding sources:

1. prefer primary, official, reputable, and current material;
2. confirm title, author/owner, date, edition/version, and jurisdiction;
3. remove duplicates and obviously weak sources;
4. separate current material from historical background;
5. split overly broad collections into focused topic groups;
6. keep confidential, credential-bearing, or unnecessary personal material out;
7. record any source that could not be imported or parsed correctly.

NotebookLM's presence in a notebook does not make a source authoritative.

## Procedure

### Stage 1. Discover

Find candidate sources using the TWOMN research standard. Create a short source ledger containing:

- source and link/location;
- type and authority;
- date/version;
- expected contribution;
- known limitation.

### Stage 2. Verify source quality

Check whether each source:

- is authentic and complete;
- is current enough for the claim;
- covers the correct plan, product, place, period, or population;
- distinguishes fact from marketing or opinion;
- has clear methods where research evidence is involved;
- conflicts with a stronger or newer source.

Exclude questionable material or retain it only with an explicit warning.

### Stage 3. Create focused source groups

Group by a useful boundary, for example:

- current official rules;
- architecture and implementation;
- security and privacy;
- price and operational cost;
- Nigerian/local market context;
- historical evolution;
- competing alternatives.

Keep one notebook or source group narrow enough that grounded answers are easy to inspect.

### Stage 4. Ask topic-specific questions

Use prompts that state:

- exact question;
- sources or group to use;
- required date/jurisdiction;
- output structure;
- need for citations;
- how to report missing or conflicting evidence.

Example:

> Using only the selected current official sources, compare the two options for the stated Nigerian use case. Cite every plan, price, quota, and eligibility claim. Separate source facts from inference and label anything the sources do not establish.

Avoid one giant prompt that mixes unrelated goals.

### Stage 5. Produce grounded summaries

Request:

- source-by-source summary first when provenance matters;
- cross-source synthesis second;
- exact contradictions and unresolved questions;
- a glossary for unfamiliar terms;
- citations attached to each material claim.

Check cited passages in the source before accepting the summary.

### Stage 6. Generate comparisons

Use equivalent criteria:

| Criterion | Option A | Option B | Evidence | Limitation |
|---|---|---|---|---|
| User-defined factor | Grounded finding | Grounded finding | Source citation | Missing context |

Include usability, recurring cost, operational burden, security, low-connectivity, existing-resource fit, and relevant Nigerian/African context.

### Stage 7. Create learning outputs

Only after the synthesis is validated, generate:

- study guide with objectives and key concepts;
- mind map showing verified relationships;
- structured tables;
- practice questions and quizzes with source-grounded answers;
- audio or video summaries where useful;
- a list of remaining questions.

Treat generated media as a convenience layer, not a replacement for checking source citations.

### Stage 8. Export a decision-ready result

Create a concise output containing:

- research objective and notebook/source-group scope;
- source cutoff/access date;
- direct findings and recommendation;
- citations;
- conflicts, missing evidence, and **NOT VERIFIED** facts;
- project implications and next action.

Do not export unsupported claims as if they came from the sources.

## Prompt pattern

> Objective: [one question].  
> Use: [named source group].  
> Context: [project, audience, jurisdiction, date].  
> Produce: [specific output].  
> Evidence rule: cite each material fact to the supplied sources.  
> Uncertainty rule: say when the sources conflict or do not answer.  
> Decision criteria: usability, security, recurring cost, operations, localization, and fit with existing systems.  
> Do not: invent facts, rely on general model knowledge for current claims, or expose sensitive information.

## Quality controls

- A citation must support the exact adjacent claim, not merely mention the topic.
- Source-grounded does not mean current; check source dates and supersession.
- A summary must preserve qualifications and scope.
- Prices, quotas, laws, public roles, product features, and policies are time-sensitive.
- Community sources may explain lived experience but should not override official current requirements.
- Nigerian/African localization must be specific, contemporary, and validated rather than stereotyped.
- Keep code recommendations conceptual unless the task separately calls for a coding environment and repository verification.

## Acceptance checklist

- [ ] The notebook has a focused objective and source boundary.
- [ ] Source quality, date, version, and authority were reviewed.
- [ ] Current and historical sources are distinguishable.
- [ ] Prompts are staged and topic-specific.
- [ ] Material facts and comparisons have checked citations.
- [ ] Contradictions and missing answers are visible.
- [ ] Study, mind-map, quiz, and media outputs derive from validated synthesis.
- [ ] Sensitive or irrelevant profile/project material was not uploaded.
- [ ] The final result states its cutoff date and **NOT VERIFIED** items.

## Handoff

Report:

- notebook purpose and source groups;
- sources added, excluded, or unsuccessfully parsed;
- date/version coverage;
- prompts used or a reusable prompt set;
- validated summaries and comparison outputs;
- citation checks performed;
- generated study/media outputs;
- conflicts, limitations, and items requiring fresh external verification;
- recommended next research or project action.
