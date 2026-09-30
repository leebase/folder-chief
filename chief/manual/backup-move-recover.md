# Backup, Move, and Recover

## The Direct Answer: How Backup Works

Folder Chief separates the **product machinery** from your **personal memory**:

1. **Product Repository:** Contains the operating contract (`AGENTS.md`), harness shims, product manuals (`chief/manual/`), and scaffolding templates (`chief/templates/`). This is tracked in Git and updated via the [reviewed fast-forward procedure](upgrade.md#2-owner-run-git-update).
2. **Owner Runtime State:** Contains the knowledge vault (`brain/`), session logs (`journal/`),
   Folder Agents (`team/`), installation capabilities (`chief/capabilities.md`), learned rules
   (`chief/learned/`), and onboarding marker (`chief/installed.md`). Substantive runtime files are
   intentionally gitignored so they stay out of ordinary product diffs. This topology reduces
   conflicts; it does not replace backup and upgrade review.

Because your personal memory is gitignored, running `git push` on the product repository **does not back up your personal memory**.

---

## Verified full-folder backup

The owner closes the AI harness and all other writers (editors, sync jobs and SQLite tools),
chooses an independent destination **outside** the installation, and copies the entire folder
using a file manager with hidden files visible. Chief never writes outside this repository.
Use a new, unused destination; never merge with or overwrite an existing backup. Inspect links
and file types first: stop on any symlink (including ancestors), devices or special files rather than
following them into unrelated data. Do not add credentials or secrets to the folder or archive.

For example, the owner can use their file manager's Copy/Paste on the closed installation
`Folder Chief` into a new `Folder Chief backup 2026-09-30` on a chosen external drive.
Include all hidden files, `.git/` when present, harness configuration, receipts and practice
lifecycle history. `brain/.sqlite-mem.db` is the derived owner database; include any adjacent
`-wal`, `-shm` and `-journal` sidecars. `chief/knowledge/product-index.db` is product data.
Do not use an export or visible-files-only selection as a full backup.

Verify the closed complete-folder copy with the [shipped byte comparison tool](../../scripts/check-owner-data.py),
including all hidden and product files. From the installation root, with the backup at the named sibling:
For `python3` examples, follow root `AGENTS.md`: probe `python3` then `python` for Python 3,
require `os.name == "nt"` on native Windows, and use the first working interpreter.
```bash
python3 scripts/check-owner-data.py --compare "../Folder Chief backup 2026-09-30" --all
```
Use the chosen physical backup path otherwise. Exit 0 means equal, 1 differences, and 2
unsafe/inaccessible/error; stop on 1 or 2, never ignore them. No configured third-party tool
is needed: the program compares exact bytes. POSIX retains `O_NOFOLLOW`/`O_NONBLOCK`;
native Windows Python 3 uses `O_BINARY` and rejects reparse points, including junctions,
cloud placeholders and ancestors. Symlinks and special files are refused. Native Windows
closed-byte and junction comparisons passed; use only approved physical normal roots and
file copies with all writers closed. The tool is not a security sandbox; never weaken checks.
These are ordinary owner-selected reads; Chief makes no outside writes. If Chief executes
them, filenames may enter a provider call; output is metadata only, never note contents.
Check that the backup can be opened/read; extract archives into a new unused directory and
compare there. Retain the verified full-folder backup separately from both installations.

A private Git vault in `brain/` can provide selected note history, but is not a whole-folder
backup: it omits other owner trees and may omit hidden DBs/sidecars. Product `git push` does
not back up ignored owner data. Do not assume remote or sync copies are complete.

## Side-by-side move, ZIP update or clean restore

This is a reversible manual owner operation, not a migration service.

1. Close all writers and make the verified external full-folder backup above. Keep the old folder.
2. For a move with no product change, copy the entire closed folder into a new unused destination
   and verify every byte, including hidden files. For a ZIP update or clean restore, instead
   extract/clone the complete chosen distribution into a new unused destination. Never overlay
   selected product files or copy old `chief/knowledge/` into a new distribution.
3. Before opening the new harness, use the file manager with hidden files visible to copy exactly
   these protected owner trees from the old folder or verified backup to the fresh distribution:
   `brain/`, `journal/`, `team/`, `chief/learned/`; also copy owner files
   `chief/capabilities.md` and `chief/installed.md` if present. Include hidden `brain/.sqlite-mem.db`
   and sidecars, all receipts, retirement events and legacy practice bytes. Inspect link/special-file
   risks before copying. If any substantive destination owner file already exists, stop and
   compare; never choose Replace, blind Merge or force-overwrite. Product `.gitkeep` placeholders
   may remain; copy owner contents only into otherwise unused owner locations.
4. From the fresh installation root, compare against the unchanged source backup before any verification logging:
   ```bash
   python3 scripts/check-owner-data.py --compare "../Folder Chief backup 2026-09-30"
   ```
   Without `--all`, this compares fixed protected owner paths, including hidden DB/sidecars,
   practices and backups, allowing new product files to differ. Stop on exit 1 or 2; only 0
   means equal. This owner comparison does not replace full-copy `--all` validation for a move
   with no product change. Keep source and the complete backup intact.
5. Run the [post-update checks](upgrade.md#3-verify-before-reopening) from the destination.
   The product manifest/index, scripts and skills must match the chosen distribution. Re-probe
   host tools and grants: copied `chief/capabilities.md` is historical evidence, not current access.
   Credentials remain in the owner's environment/keychain. Stale/unverified recall stays inactive.
6. Only after verification, open the new folder in the selected harness. Read the profile, journal
   and dated hot-state; migration does not confirm stale priorities or prove cross-harness recall.
   Retain both folders and the verified external backup through owner acceptance.

If the derived owner DB is missing, preserve the Markdown and use only
[owner-requested bounded receipt recovery](memory.md#owner-requested-recovery-of-a-lost-derived-owner-db).
Do not automatically crawl, replay, delete or guess an index. Derived DB recovery cannot recover
lost Markdown; restore missing source bytes from a verified backup first.

## Rollback and recovery

Close all writers. Preserve both the updated folder and old folder/verified backup separately.
Compare protected owner inventories and hashes, explicitly identifying owner files created or
changed since the update. If owner data is unchanged, the owner can reopen the intact old
installation as a whole-folder rollback; for a Git update, reopen the verified external backup
(the old installation copy), not a Git reset. If newer owner data exists, do not restore the older
folder over it or mash old/new product files together. Keep both copies, compare the changed
owner files, and ask the owner which history to retain before any reconciliation into a fresh
working folder. Recheck product compatibility and recall; keep both originals and backup.

For individual corruption, inspect raw sources and backups and prepare a dated correction rather
than overwriting owner words or finalised indexed sources. Preserve original hashes, receipts,
practice versions and retirement history; link new records to the old ones as described in
[Memory](memory.md#correction-supersession-and-contradiction). Missing scaffolds supply structure,
not lost knowledge or evidence of active teaching.

---

## Reconstructing Missing State Files from Scaffolds

If runtime state files are missing, accidentally deleted, or corrupted, the Chief can repopulate default scaffolds from `chief/templates/scaffolds/` without overwriting existing data:

| Target Path | Source Scaffold | Description |
|---|---|---|
| `brain/me.md` | `chief/templates/scaffolds/brain-me.md` | Owner profile, work overview, and preferences |
| `brain/state/today.md` | `chief/templates/scaffolds/brain-today.md` | Current daily priorities, `as_of` date, and open loops |
| `brain/index.md` | `chief/templates/scaffolds/brain-index.md` | Vault map and index navigation |
| `brain/log.md` | `chief/templates/scaffolds/brain-log.md` | Vault activity and memory change log |
| `brain/dashboards/tasks.base` | `chief/templates/scaffolds/tasks.base` | Obsidian Bases task dashboard view |
| `brain/.obsidian/app.json` | `chief/templates/scaffolds/obsidian-app.json` | Optional Obsidian vault settings |
| `brain/.obsidian/core-plugins.json` | `chief/templates/scaffolds/obsidian-core-plugins.json` | Optional Obsidian core-plugin settings |
| `chief/capabilities.md` | `chief/templates/scaffolds/capabilities.md` | Installation capability verification registry |
| `team/ROSTER.md` | `chief/templates/scaffolds/team-roster.md` | Active and retired Folder Agents registry |
| `journal/YYYY-MM-DD.md` | `chief/templates/scaffolds/journal-entry.md` | Session-wrap journal shape |
| `chief/learned/YYYY-MM-DD-<meaningful-slug>-v<N>.md` | `chief/templates/scaffolds/learned-lesson.md` | Immutable explicitly taught scoped practice version; separate receipts and lifecycle records are preserved alongside it |

Session startup automatically populates only the missing core files named in `AGENTS.md`.
The Obsidian files and task dashboard are optional copies; journal and learned files are created
when their corresponding lifecycle events occur. Restore practice versions, separate receipts and lifecycle records together, preserving all legacy bytes; restored flags alone do not activate practices (see [Memory](memory.md#applicable-work-recall-and-legacy-safety)). Never overwrite an existing owner file merely
to make it match a scaffold.

If `brain/me.md` was deleted, onboarding is still complete as long as `chief/installed.md` exists; the owner can recreate the profile directly. If `chief/installed.md` is removed, onboarding resets: the next real task runs first, without a forced three-question interview. Deleting a marker does not erase other owner history. A current-answer fix creates no automatic lesson or practice.

---

## Secret Exposure and Leak Recovery

If a secret ever reaches a file or git history:
1. Immediately revoke the token at the providing service (GitHub, Google, Slack, etc.).
2. Follow the leak recovery procedure in [Security](security.md#git-leak-recovery-procedure) using `git-filter-repo` to purge the secret string or file across all commits.
3. The Chief does not perform external revocations or force-push history rewrites. It can prepare
   the recovery commands and verification checklist for the owner to execute in their own tool.

---

## Removing an installation

There is no background uninstall service. The owner closes the AI tool and all writers, checks
that the independent external full-folder backup is verified and readable, then uses their file
manager to delete **only the selected installation folder** after checking its exact path.
Chief performs no autonomous deletion or outside-folder writes. Keep the backup until the owner
separately decides its retention; do not delete it as part of installation removal.

Deleting the folder does not revoke credentials or remove provider transcripts, remote Git
repositories, cloud/sync copies or external backups. Those have independent owner-controlled
retention/removal procedures; no automatic cleanup or credential action is implied.
