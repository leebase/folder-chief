# For Developers: Architecture & Technical Reference

> **How Folder Chief works under the hood.**

The **underlying AI harness is the agent**. The folder supplies the Chief job, Markdown practices, evidence, and local recall. There is no Folder Chief service or `node_modules` runtime. Setup can install a standalone `bin/sqlite-mem` executable and create local SQLite index files; the executable and derived owner index are not authority for the Markdown vault. Finite technical evidence covers Linux x86-64 previous CLI/proxy/interactive runs; Windows x86-64 Git Bash/native Python automatic acquisition (9.555 seconds), product/owner semantic source hashes, backup-byte and junction refusals, and an owner-preserving Git update; and M5 Darwin arm64 acquisition (3.475 seconds), prebuilt index verification, and sourced product/owner semantic recall. Native Windows/Mac agent UI journeys and genuinely uncoached non-Lee human use remain unproved. Intel Mac and Linux ARM are unverified and outside supported V1 scope; archive existence is not native proof. See [testing status](testing-status.md).

The product version authority is [`chief/VERSION`](../chief/VERSION), currently carrying marker `1.0.0` with **Unreleased public testing candidate** status. Source identity comes from the actual checked-out commit or distribution manifest; the marker does not establish a released 1.0.0 feature set. Changes belong under **Unreleased** in the [change history](../CHANGELOG.md); see [V1 Product Contract](product-contract-v1.md).

---

## Core Technical Architecture

```
folder-chief/
├── AGENTS.md                  # Canonical behavioral contract (measure after settled edits)
├── CLAUDE.md                  # Pointer entry point for Claude Code (@AGENTS.md)
├── GEMINI.md                  # Mirror pointer for Google Gemini CLI
├── .claude/
│   ├── settings.json          # Claude Code configuration
│   └── skills/                # Agent skills following the SKILL.md specification
├── .gemini/
│   └── settings.json          # Workspace context file bindings
├── brain/                     # Gitignored owner memory vault
│   ├── me.md                  # Owner profile and operating preferences
│   ├── index.md               # Knowledge map and navigation index
│   ├── log.md                 # Durable knowledge mutation ledger
│   ├── inbox/                 # Raw incoming notes and dropped documents
│   ├── sources/               # Immutable raw source documents
│   ├── notes/                 # Sourced, compiled knowledge notes
│   └── state/                 # Current operational state (today.md, tasks/)
├── chief/                     # Product self-model and manual
│   ├── manual/                # Detailed guides read on-demand
│   ├── VERSION                # Checked-out product version authority
│   ├── capabilities.md        # Gitignored, installation-local capability registry
│   ├── learned/               # Gitignored correction/rule lessons
│   └── templates/             # Scaffolds for runtime files and specialist workspaces
├── docs/                      # User-facing adoption and getting started guides
├── journal/                   # Daily operational session logs (gitignored)
└── team/                      # Specialized Folder Agent workspaces (gitignored)
```

---

## Instruction Payload Budget

For bounded startup input and compatibility across diverse terminal AI harnesses (including strict token ceiling constraints), always-loaded root instructions are strictly budgeted. AI provider usage and charges follow the owner's plan:

- **Line Count:** The target is **< 150 lines** for `AGENTS.md`. Historical prose-reflow measurements were 146 lines; measure the settled candidate before publication.
- **Combined Byte Budget:** The target across `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.claude/settings.json`, and `.gemini/settings.json` is **< 24 KiB** (24,576 bytes). The historical 22,506-byte measurement predates later root edits and is not a current measurement.
- **On-Demand Knowledge:** Detailed procedures, capability guides, and security protocols live in `chief/manual/` and are read by the model on-demand when relevant questions are asked.

---

## Memory Compilation Model

Folder Chief implements a direct **compilation model** for personal knowledge (inspired by Andrej Karpathy):

1. **Ingest:** Raw documents placed in `brain/inbox/` are moved untouched to `brain/sources/`.
2. **Compile:** The Chief extracts key facts, links, and operational details into dated Markdown notes in `brain/notes/`.
3. **Index:** `brain/index.md` maintains a structured map of all active topics and files.
4. **Query & Semantic Recall:** First-class local semantic recall uses the derived owner index to retrieve relevant candidates alongside `brain/index.md`. The Chief opens each relied-on source Markdown and compares its retrieved hash with local SHA-256 before relying on it; missing or conflicting evidence fails closed. Markdown remains authoritative; finite native runtime evidence and outstanding human/UI limits are recorded in [testing status](testing-status.md).
5. **Visual Graph:** Interlinked notes form a native Obsidian-compatible graph. See [Using with Obsidian](using-with-obsidian.md).


---

## The Specialist Workspace Pattern

Folder Agents in `team/<name>/` are created by copying `chief/templates/folder-agent/`. Each specialist directory is completely self-contained with its own `AGENTS.md`, `direction.md` instruction queue, `work/` output folder, and acceptance test scenarios in `tests/acceptance.md`.

Accepted specialist roles are bounded work that the Chief invokes interactively, on demand, from the current root session; an extra terminal is not mandatory. Roles may perform safe in-folder work or propose patches within their assigned scope. Actual harness access governs execution: prose grants no permissions. Roles stop normally at their boundary and return evidence for owner acceptance; the Chief verifies accepted findings before synthesizing them into `brain/`.

---

## Session and Rule Lifecycle

- **Re-entry:** Read `brain/me.md`, today's journal when present, and the dated `brain/state/today.md` hot-state brief.
  Before applicable work, semantically retrieve relevant practices through the owner index; open each relied-on source,
  compare its retrieved hash with local SHA-256, and verify scope, direct-owner future approval, boundary, receipt and
  latest valid linked retirement event (including events absent from retrieval). Missing/conflicting lifecycle evidence
  fails closed; never automatically read all active or legacy `promoted` files.
- **Checkpoints and wrap:** Checkpoint useful work in dated results, append journal references,
  and refresh hot-state with observation dates, next actions and partial/unknown gaps. Wrap
  supplements checkpoints: reconcile actual observations, retain stale carried-item dates,
  persist durable learning, and report the written paths.
- **Explicit teaching:** A correction to the current answer does not automatically create an
  `observed-once` future rule. An explicit owner correction for future behavior takes effect
  immediately within its stated scope; repetition alone never promotes a practice.
- **Inspectable practices:** Keep the owner's wording, scope, and dated history in `chief/learned/`.
  Owners can explicitly revoke or replace a practice; preserve its prior wording and history.
  Retrieval finds candidates; inspect authoritative Markdown and verify its source hash before reliance.
- **Evidence:** These are the approved teaching requirements; production evidence remains OPEN.

The canonical details remain in `AGENTS.md` and [`chief/manual/memory.md`](../chief/manual/memory.md).

---

## Documentation and Release Maintenance

When product contracts change:

1. Update `AGENTS.md` first when behavior changes; otherwise keep the task documentation-only.
2. Reconcile `README.md`, `docs/`, `chief/manual/`, and affected templates against that contract.
3. Add an evidence-backed entry under **Unreleased** in `CHANGELOG.md`.
4. Change `chief/VERSION` only when a maintainer intentionally assigns a product version.
5. Before publishing, verify local links, version references, ignored owner-state paths, the
   instruction payload budget, and `git diff --check`; then inspect the complete diff.

Tracked `.gitkeep` files anchor empty runtime directories. Substantive owner data below
`brain/` (including `dashboards/` and `.obsidian/`), `journal/`, `team/` (including `ROSTER.md`), `chief/learned/`, plus `chief/capabilities.md` and
`chief/installed.md`, must remain untracked. The reviewed candidate excludes the legacy tracked `brain/me.md.bak` stub; a Git merge of its deletion would remove it from an older working tree. Owners must follow the [legacy new-folder migration](../chief/manual/upgrade.md#legacy-installations-migrate-into-a-new-folder) and preserve owner bytes instead of pulling that deletion, and `build-platform-bundle.py` already rejects owner data. Never use owner runtime data as a documentation fixture.

### Environment & Zone Boundaries

Maintainers must preserve three strict environment boundaries:
1. **Product Source:** The public repository (tracked on GitHub), identified by its actual commit or distribution manifest; this development candidate is not a public V1 release.
2. **Dogfood Installation:** A separate, private operational instance carrying personal data. Never mixed with product source.
3. **Disposable Tests:** Ephemeral test checkouts (`/tmp/...`) executed in isolated environments.

Product zones (root instructions, `README.md`, `CHANGELOG.md`, `chief/VERSION`, tracked docs, templates, scripts, and `.claude/skills/`) are separate from owner runtime zones (`brain/`, `journal/`, `team/`, `chief/learned/`, `chief/capabilities.md`, `chief/installed.md`) and derived runtime files (`bin/sqlite-mem`, `brain/.sqlite-mem.db`). The implemented [upgrade guide](../chief/manual/upgrade.md) requires a closed installation and backup, then a reviewed SHA with a fast-forward-only Git update. ZIP updates use a new directory, copy only owner data, and retain the new product index. `check-owner-data.py` provides byte comparisons for preservation checks. Finite Windows and Apple Silicon native runtime proof exists; native agent UI and uncoached human proof remain pending. See [V1 Product Contract](product-contract-v1.md).
