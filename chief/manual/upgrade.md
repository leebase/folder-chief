# Upgrading Folder Chief & Ownership Lifecycle

This document details how Folder Chief handles product updates, the file preservation manifest,
remote repository topology, moving/relocating installations, and recovering state files.

## The Git-Native Upgrade Model

Folder Chief is distributed via Git. Because your folder retains a Git connection to the upstream
product repository, updates are applied using reviewed Git fast-forward merges without proprietary daemons.

### 1. Cloning Upstream
To install Folder Chief, clone directly from the product repository:
```bash
git clone https://github.com/leebase/folder-chief.git folder-chief
cd folder-chief
```

### Legacy installations: migrate into a new folder

Older Git installs can contain tracked `brain/me.md.bak`. The current product removes that tracked file; a fast-forward would delete it even though the new ignore rules cover backups. This incoming owner-path deletion triggers the refusal below. Do not pull or merge it into your owner installation.

1. Close every writer and make an independent full-folder backup, including hidden files and SQLite sidecars. Verify that backup against the closed original using the backup guide. Leave the original installation unchanged for rollback.
2. Clone the reviewed current product or extract its complete source ZIP into a new physical folder. Review the acquired product. Do not copy the old `.git`, product files, scripts, or product index over it.
3. Inventory the protected owner paths in the verified backup: `brain/` including `me.md.bak` and hidden DB/sidecars, `journal/`, `team/`, `chief/learned/`, `chief/capabilities.md`, and `chief/installed.md`. Preserve and resolve any destination collisions before copying; never blindly Replace, Merge, or overlay the installation. Copy only this owner state, keeping the new product index and matching manifest.
4. With both folders still closed, run from the NEW folder, using its shipped tool and working Python 3 interpreter:
   ```bash
   python3 scripts/check-owner-data.py --compare "/path/to/closed-original-or-verified-backup"
   ```
   Exit 0 establishes equal protected owner bytes; exit 1 means differences and exit 2 means unsafe/inaccessible/error. Stop on either failure and preserve both copies. The restored backup remains ignored, not tracked or published.
5. Continue at “Verify before reopening” below in the NEW folder. Do not perform the old-folder merge. Retain the closed original and independent backup until verification and owner review are complete.

### 2. Owner-run Git update
Close the interactive harness and every writer to this installation first. The owner makes
an independent, verified full-folder backup outside the installation, including hidden files
and SQLite sidecars, following [Backup, Move, and Recover](backup-move-recover.md).
Chief may explain local evidence; the owner performs fetch, merge and external backup operations.
From the installation root, verify the closed complete-folder copy, including hidden and product files:
For `python3` examples, follow root `AGENTS.md`: probe `python3` then `python` for Python 3,
require `os.name == "nt"` on native Windows, and use the first working interpreter.
```bash
python3 scripts/check-owner-data.py --compare "../Folder Chief backup 2026-09-30" --all
```
This example assumes the backup is the named sibling; use the chosen physical backup path otherwise.
Exit 0 means equal; 1 means differences; 2 means unsafe/inaccessible/error. Stop on 1 or 2.

From the installation directory, run these read-only checks before fetching:
```bash
git status --short --untracked-files=all
git diff
git diff --cached
git ls-files -- brain journal team chief/learned chief/capabilities.md chief/installed.md
git remote -v
```
Inspect tracked product customizations as well as owner files. If the tree is dirty, stop and
preserve customizations separately; do not force, reset, clean or silently discard them.
Tracked `.gitkeep` placeholders are expected; substantive owner content must not be tracked.
Choose the intended remote (`origin` below; substitute `upstream` consistently if configured):
Run in Bash; stop on every failed command or rejected review. Record both full commit IDs.
```bash
preupdate_head=$(git rev-parse --verify 'HEAD^{commit}') || exit 1
git fetch origin || exit 1
reviewed_commit=$(git rev-parse --verify 'origin/main^{commit}') || exit 1
readonly preupdate_head reviewed_commit
printf 'Pre-update HEAD: %s\nReviewed target: %s\n' "$preupdate_head" "$reviewed_commit" || exit 1
git diff --name-status "$preupdate_head" "$reviewed_commit" || exit 1
git diff "$preupdate_head" "$reviewed_commit" || exit 1
git diff "$preupdate_head" "$reviewed_commit" -- .gitignore brain journal team chief/learned chief/capabilities.md chief/installed.md || exit 1
git ls-tree -r --name-only "$reviewed_commit" -- brain journal team chief/learned chief/capabilities.md chief/installed.md || exit 1
git merge-base --is-ancestor "$preupdate_head" "$reviewed_commit" || exit 1
```
Inspect all incoming changes and tracking/ignore changes. Refuse incoming owner-path changes,
including placeholder changes, new tracking of owner files or weakened ignore protection.
A nonzero ancestry check, divergence or conflict means stop and retain the backup; do not
force or resolve by deleting local work. When these checks pass:
```bash
test "$(git rev-parse --verify 'HEAD^{commit}')" = "$preupdate_head" || exit 1
git merge --ff-only "$reviewed_commit" || exit 1
```
Do not fetch again during this update. Later remote changes wait until the next fetch and review;
the local merge applies only the immutable full commit ID reviewed above.

### 3. Verify before reopening
Product updates include scripts, skills, shims, templates, manuals, `chief/knowledge/` product
index and its manifest: use one complete matching commit, never a partial product overlay.
Immediately after merge, **before** any new verification journal/log entries, run the
[shipped byte comparison tool](../../scripts/check-owner-data.py) from the installation root:
```bash
python3 scripts/check-owner-data.py --compare "../Folder Chief backup 2026-09-30"
```
Without `--all`, it compares fixed protected owner paths, including hidden DB/sidecars,
practices and backups, allowing new product files to differ. Owner bytes must be unchanged.
Stop on exit 1 (differences) or 2 (unsafe/inaccessible/error); only 0 means equal.
POSIX retains `O_NOFOLLOW`/`O_NONBLOCK`; native Windows Python 3 uses `O_BINARY` to read
exact bytes and rejects reparse points, including junctions, cloud placeholders and ancestors.
Symlinks and special files are refused; native Windows closed-byte and junction comparisons
passed. Use only approved physical normal roots and file copies with all writers closed;
the tool is not a security sandbox. Never weaken checks; no third-party comparison tool is needed.
These are ordinary owner-selected reads; Chief makes no outside writes. If Chief executes
them, filenames may enter a provider call; output is metadata only, never note contents.
Then, from the updated folder, the owner runs:
```bash
python3 scripts/verify-product-index.py
bash scripts/setup-sqlite-mem.sh
python3 scripts/folder-recall.py info product
python3 scripts/folder-recall.py info owner
```
Setup must pass its functional probe using disposable databases, not mutate the owner DB.
Do not save, replay or rebuild owner recall as an update check. Recompare owner bytes after
checks; exclude only explicitly recorded new verification log/journal entries, preserving and
comparing their pre-entry versions too. Unexplained changes mean stop and preserve both copies.
Failed verification or stale hashes leave the affected recall scope inactive; retain the exact
failed command for retry. Successful `info` alone does not establish source-validated semantic
recall: inspect relied-on Markdown and matching hashes before marking it active.

Product Git push does **not** back up ignored personal memory. Preserve the backup and
pre-update commit identifier until verification and owner review are complete.

---

## Clone vs Fork vs ZIP

- **Clone (Recommended):** `git clone https://github.com/leebase/folder-chief.git`. Retains git history
  and enables reviewed fast-forward upgrades using the procedure above.
- **Fork:** Forking directly on GitHub creates a repository in your GitHub account. Note that GitHub forks
  of public repositories default to public visibility, and forks only track the product files (since personal
  memory remains gitignored). A standard clone is recommended.
- **Download ZIP:** ZIP installations have no Git update history. Download the chosen complete
  distribution and extract it to a **new sibling folder**, never over the existing installation.
  Follow the side-by-side owner-state copy in [Backup, Move, and Recover](backup-move-recover.md).
  Do not manually overwrite selected manuals, templates, scripts, skills or product indexes.

Public `main` supplies only what is actually published there, not a future unreleased candidate.
A `1.0.0` baseline plus an **Unreleased** changelog is not evidence of a published release tag.
Choose and record the actual commit/archive provenance; never invent a version or tag.

---

## The Upgrade Manifest: What changes vs what is preserved

Folder Chief maintains strict physical decoupling between product machinery and owner state.

### Replaced / Updated on product upgrade (`upstream/main`)
These files contain upstream product logic and documentation:
- `chief/manual/` — Product documentation and self-knowledge manuals.
- `chief/templates/` — Standard templates (e.g. `folder-agent/`) and runtime scaffolds (`chief/templates/scaffolds/`).
- `scripts/`, shipped skills and `chief/knowledge/` — Matching recall tooling, product index and manifest.
- `chief/VERSION` — Product version tracking.
- `CHANGELOG.md` — Evidence-backed history, including work not yet assigned a later version.
- `AGENTS.md` & platform shims (`CLAUDE.md`, `GEMINI.md`, `.gemini/settings.json`, `.claude/settings.json`) —
  The canonical operating contract and platform configuration.

### Preserved owner-state paths under the current topology
These paths contain your personal identity, memories, notes, and team configuration. Because they are
untracked runtime files in the product repository, they stay out of ordinary upstream diffs:
- `brain/` — Your entire Obsidian-compatible vault (`me.md`, `sources/`, `notes/`, `state/`, `dashboards/`, `index.md`, `log.md`, `.obsidian/`). Tracked `.gitkeep` anchors are product placeholders; substantive runtime content is ignored.
- `journal/` — Your operational session journals and historical logs.
- `team/` — Your Folder Agents (`team/<agent-name>/`) and active `team/ROSTER.md`.
- `chief/capabilities.md` — Your installation's capability registry.
- `chief/learned/` — Explicitly taught scoped practices with immutable versions, separate receipts and lifecycle events; retained legacy lessons stay inactive until evidenced direct-owner future approval supports a new version. Preserve every byte during upgrades.
- `chief/installed.md` — Your local onboarding marker.

---

## Moving, ZIP updates and rollback

Use the owner-run [side-by-side procedure](backup-move-recover.md#side-by-side-move-zip-update-or-clean-restore).
Keep the old installation and verified external backup. Rollback preserves both folders and
compares newer owner files before choosing a working copy; never blindly restore an old whole
folder over newer knowledge. For Git rollback, reopen the verified external backup (the old
installation copy), not a Git reset. Copied capability records do not transfer host grants: re-probe.

---

## Reconstructing Broken or Missing State Files

If a state file is accidentally deleted, corrupted, or missing after a migration, the Chief can reconstruct standard default structures from `chief/templates/scaffolds/`:
- `chief/templates/scaffolds/brain-me.md` $\rightarrow$ `brain/me.md`
- `chief/templates/scaffolds/brain-today.md` $\rightarrow$ `brain/state/today.md`
- `chief/templates/scaffolds/brain-index.md` $\rightarrow$ `brain/index.md`
- `chief/templates/scaffolds/brain-log.md` $\rightarrow$ `brain/log.md`
- `chief/templates/scaffolds/tasks.base` $\rightarrow$ `brain/dashboards/tasks.base`
- `chief/templates/scaffolds/obsidian-app.json` $\rightarrow$ `brain/.obsidian/app.json`
- `chief/templates/scaffolds/obsidian-core-plugins.json` $\rightarrow$ `brain/.obsidian/core-plugins.json`
- `chief/templates/scaffolds/capabilities.md` $\rightarrow$ `chief/capabilities.md`
- `chief/templates/scaffolds/team-roster.md` $\rightarrow$ `team/ROSTER.md`
- `chief/templates/scaffolds/journal-entry.md` $\rightarrow$ `journal/YYYY-MM-DD.md`
- `chief/templates/scaffolds/learned-lesson.md` $\rightarrow$ `chief/learned/YYYY-MM-DD-<meaningful-slug>-v<N>.md`

The Chief initializes only the missing core files listed in `AGENTS.md` at session startup.
Obsidian files and the task dashboard are optional copies; journal and learned files are created
when their lifecycle events occur. Practice versions, separate receipts, lifecycle events and legacy files must be preserved, not reconstructed as active teachings; see [Memory](memory.md). Reconstruction must never overwrite an existing owner file.

---

## Stop conditions and rollback

There is no background updater or migration service. On a failed check, divergence, conflict,
unexpected owner-file change or stale index, stop, retain both installations and the external
backup, and follow [rollback and recovery](backup-move-recover.md#rollback-and-recovery).
Do not use `reset --hard`, `clean`, force-pull or a blind restore to make checks pass.
