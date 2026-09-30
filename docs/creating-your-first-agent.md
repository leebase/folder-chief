# Create an Employee Through Chief

Say: “Create an employee who keeps our API examples synchronized with the implementation.” Chief proposes an **API Example Steward**, using supplied sources and preparing fixes in its own workspace. You do not write a system prompt or open another terminal. Chief does the named work in this root conversation when you ask.

Chief asks only what's missing: where the examples and implementation are, and what observable check would show the result is right. Sources are read-only by default; proposed patches stay in the role's work folder. Creating a role grants no source edits, outside writes or tool permissions.

Before creating anything, Chief previews name, job, source scope, outputs, owner-only actions, on-demand cadence, evidence, success and practices for your acceptance. “Every Friday” means a reminder ritual for you to invoke, not a scheduled run.

## What gets created

After acceptance, Chief chooses an unused safe slug and copies the existing template to `team/api-example-steward/`: compact `AGENTS.md` (at most 100 lines), existing harness shims, `direction.md`, `notes/`, `work/`, `log.md` and `tests/acceptance.md`. Existing roles are never overwritten.
Chief checks actual readable files and canonical paths without symlink escape, plus a normal case and a stop case. Missing access or an unverifiable outcome leaves the role draft with a concrete explanation. Explicitly accepted outside sources also need actual harness read permission; supplied in-folder copies are an alternative. Role writes stay inside its workspace.

You may ask Chief to prepare an explicit one-action approval for applying a reviewed edit. Before any permitted action, Chief checks current root instructions and harness authority and shows the exact file and change. A role contract supplies no standing permission. If current authority forbids the action, including outside-root writes, Chief explains the limitation and offers a patch for you to apply.

## First useful assignment

Chief offers: “Check one API example now.” On your request it compares an opened example to opened implementation, leaves a dated cited report and proposed patch in role work/, and shows what was checked and what remains unknown. For example, `limit` versus implemented `page_size` is an observable mismatch; it does not prove the corrected example runs. Unavailable implementation means stop and ask, not guessed success.

For a different job, say: “Create a Receipt Organizer for these receipts.” With two readable Markdown receipts for 12.50 and 7.25 in the same currency, the first assignment can produce a source-linked table and checked total of 19.75. Missing currency or conflicting amounts means mark unknowns and ask. Originals stay unchanged; nothing is transmitted or filed.

Creating the workspace is only setup. Chief must inspect the first result against its sources before reporting useful work. Results retain actual timestamps, source dates, assumptions, unknowns and draft status unless you explicitly adopt them.

## Control and history

“Disable this employee” stops assignments and preserves files. “Retire it” marks it retired at the same path, preserving links and history. Reactivation checks your acceptance, current scope and actual access again. Deletion is a separate explicit choice after a preview of affected files, links and backup/history; retirement does not delete.
Chief handles roster, journal and shared brain indexing; specialist results stay inside the role. Custom role data survives product upgrades. A correction fixes the current output with preserved history; saving a future preference is not part of this step.
These Markdown boundaries guide behavior; the underlying harness supplies actual permissions. See [the role procedure](../chief/manual/agents.md).
