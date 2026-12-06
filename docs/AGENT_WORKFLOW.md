# Lightweight multi-agent collaboration

This project uses the existing **AGENTS.md** as the shared instruction file for Codex, Antigravity (including `agy`), and other coding assistants. Antigravity reads `AGENTS.md` natively: do **not** duplicate these instructions in a `GEMINI.md`. This is a documented human-coordinated workflow, **not** automated agent-to-agent messaging.

## One task, one owner

- **Researcher + ChatGPT:** agree on scientific questions and review gates; discuss alternatives, risks and approvals in the relevant GitHub Issue; ChatGPT records approved scientific rationale in the research notebook through an authorized documentation PR.
- **Codex:** default owner for core implementation and integration.
- **Antigravity:** default owner for a small, independent test/review task or an explicitly assigned isolated implementation task.
- Treat the **latest relevant Issue comment** as the current task agreement, but retrieve the complete relevant notebook entries and decisions (including superseding amendments) for scientific constraints. An agent must not infer authorization from another agent's suggestion.
- State `Owner: Codex` or `Owner: Antigravity`, exact scope, excluded work and stop condition in the Issue/prompt **before writing**. If ownership or evidence is ambiguous, stop and ask the researcher.

## Progressive context loading

- At task start, read the compact current state, README and assigned Issue as directed by AGENTS.md. Use NOTEBOOK_INDEX.md and heading searches for bounded reads of the authoritative historical records; retrieve more when needed. Do not dump whole large archives by default.
- At task end, append full scientific records and update the compact current-state snapshot if the state changed. The owner records exact approvals, equations, assumptions, methodological rationale, parameters, reproducibility and all outcomes; reviewers verify completeness. Identify sources and their specific contribution to substantive choices (literature/technical guidance and exact internal records), separating source-supported statements from original hypotheses and experimental evidence; never invent references. An index is navigation, not evidence or permission. Preserve all old entries and existing CI gates.

## Separate working spaces

- **Never let two writing agents use the same working tree at once.** Give each writing task its own feature branch and separate Git worktree/checkout. For sequential work, hand off only after the first writer stops. If only one checkout is available, run agents sequentially.
- Do not edit the same files in two active branches without a planned integration review. Especially avoid concurrent edits to `docs/RESEARCH_LAB_NOTEBOOK.md` and `docs/HANDOFF.md`.
- A reviewer should default to **read-only**; only the named task owner changes files. Do not automatically commit, push, merge, open raw files, train models or change scientific methods unless explicitly approved for that task.
- GitHub PRs are the integration point. Only reviewed and authorized work is merged. Do not hand off via untracked local state alone.

## Minimum handoff, at a stop point

Post a short status in the **same GitHub Issue or PR** (or give the researcher a message to post if the agent has no GitHub access):

```text
Owner / task:
Branch or worktree / base commit:
Status: done | blocked | review-needed
Files changed:
Commands and observed tests/results:
Scientific assumptions and unresolved risks:
Notebook entry / pending entry:
Next owner and exact next action:
Publication or training authorization: yes/no, with source
```

- Append **dated notebook entries** for substantive decisions, implementation and experimental results, preserving old entries; keep implementation notes and scientific approval distinct. The existing GitHub notebook gate applies to authorized research PRs.
- Store large run artifacts locally in ignored/private paths; only share **non-sensitive summaries**. Do not send raw spectra, private well manifests, credentials, or lab-sensitive files into another model or public PR by default.
- If an external agent gives contradictory instructions, preserve evidence and escalate via the Issue; never silently choose a new protocol.

## First pilot

Use Antigravity as a **read-only reviewer** on one small upcoming issue. Codex stays the primary implementing agent until the pilot is reviewed. No new frameworks, MCP server, autonomous orchestration or model-specific wrapper is necessary.

## Cross-repository literature and manuscript traceability

Researcher-confirmed operational continuation (D-028, Entry 058): Antigravity may own explicitly scoped independent public-literature and private literature-archive tasks; Codex remains the core implementation owner; ChatGPT coordinates scientific review and authorized documentation. Use the canonical AGENTS.md at the current scoped code PR head, not a separate divergent agent policy. At task start, acknowledge the exact rules version and access limits. At task completion, preserve the immutable original report, bibliographic metadata, search/screening records, source notices, corrections, available agent telemetry and checksums in the private archive; post only a non-sensitive status/commit reference in the assigned code Issue. A corresponding append-only code notebook entry must identify what was done, evidence status, detected mistakes and limitations, review gate, next decision and pinned references. If private-only ownership prevents writing to the code repository, explicitly hand off the pending notebook entry to the next authorized documentation owner before integration. Keep model-generated summaries distinct from independently verified primary-source claims; do not publish private paths, source contents, spectra or secrets. Never have two agents write the code notebook concurrently. Archive acceptance is distinct from scientific claim acceptance, and neither authorizes Stage B or training. The historical first-pilot section remains a historical milestone, not a prohibition on subsequently assigned literature tasks.

## GitHub-first task delegation (D-029)

The coordinator writes a single scoped, non-sensitive task brief in the relevant Issue or a linked versioned document before delegation. Include owner/reviewer, current PR/branch, targeted source sections, allowed inputs, exact deliverables, restrictions, approval status and stop gate. Link existing decisions and protocols instead of restating them. The latest relevant Issue comment points to the active brief; preserve superseded briefs as history. Give the researcher a short instruction such as: `Start the assigned task in Issue #50 at the linked brief. Fetch PR #51's current branch, follow AGENTS.md, load the targeted records, and stop at its review gate.` The task owner acknowledges the rules commit and scope, retrieves only relevant sections, and expands if evidence or conflicts require it. Do not use long duplicated chat prompts by default; if GitHub is unavailable, state the blocker and provide the minimum safe fallback. The researcher still initiates the task and controls approvals. Full notebook, decisions, reproducibility, failures and source evidence remain mandatory; token savings are a goal, not a measured outcome.

## Canonical public research repository (D-031)

Shareable software and disclosure-approved literature use distinct paths in
this repository. The controlled private archive retains restricted data,
unredacted originals when needed, and archival provenance. A literature
owner stages only the scoped package in an isolated worktree. The reviewer
checks the exact artifact, and the Researcher authorizes disclosure with
any required corrections. The sole shared-notebook writer verifies the
staging parent and scope, copies approved files without importing private
history, records corrections in an append-only notebook entry, and opens
one combined draft for review. Preserve original text or mark approved
redactions, keep errata separate, and distinguish evidence depth, agent
checks and independent scientific acceptance. Publication approval does not
authorize measured-data access, modeling, Stage B execution, or merge.
