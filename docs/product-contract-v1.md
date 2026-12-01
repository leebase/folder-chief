# Folder Chief: current product contract

## Status and distribution
As of September 30, 2026, Folder Chief is a public testing candidate, not a human-accepted V1 or tagged release. The historic VERSION value of 1.0.0 does not establish acceptance. Historical baselines remain in Git history.
Clone https://github.com/leebase/folder-chief.git or download the [GitHub source ZIP for main](https://github.com/leebase/folder-chief/archive/refs/heads/main.zip). There are no tagged or platform-specific bundles; the Windows builder refusal remains unchanged.
Use the [README](../README.md) and job files from the same checkout or archive. The [training storyboard](user-training-video.md) is teaching material, not evidence of a generated video. The uncoached human pilot remains OPEN and must receive no video before observation.

## Identity and runtime
Folder Chief is a free AI chief of staff that lives in a folder of files you own. Its MIT-licensed files package standing jobs, explicitly taught practices, local recall, and history; an existing working Claude Code or Codex supplies the agent. Provider costs and privacy terms are separate.
Setup requires Python 3, Bash, curl, and archive tools; Windows uses Git Bash and native Python. Five-minute setup is a target, not a guarantee.
Acquisition and execution require the owner's ordinary harness approval. The pinned checksum verifies integrity; the semantic probe verifies operation. Denial or failure leaves recall truthfully inactive, with a retry path.
Local embedding works offline after its required fetch. This does not make the cloud agent offline.
There are no background services, server, Factory runtime, router, unattended monitoring, reminders, default sends, or default writes outside the chosen folder.

## Jobs, decisions, and authority
Project Guide, Decision Partner, and Follow-through Steward are the three named jobs. Their results are dated, sourced Markdown; recommendations remain drafts until the owner adopts them. They must not invent promises or dates.
Coach, Researcher, Advisor, and Skill Builder were added after the September 30 candidate. Coach teaches an owner new to AI during real work, records only observed progress in the owner's vault, never delays urgent work, and adds no authority. Researcher results label each finding Verified (source opened and quoted), Reported, or Unverified, and never contain an invented citation. Advisor works from the owner's practice profile in `brain/me.md` and shipped domain packs; it is not a licensed professional, holds the owner's stated scope, and marks work that needs one. Skill Builder writes owner procedures to `brain/skills/`, which are owner data; only direct owner instruction creates, activates, changes, or retires a skill, and a skill grants no tool authority. Chief offers a skill, and creates nothing without a yes, when it has done the same kind of task three times. These four jobs have machine checks only and no human pilot.
A further employee role can be created conversationally, with actual scope, access, change approval, and checks established before acting. Role prose does not grant access or tool authority.
The current fix applies to current work; it is not a future standing instruction. Future teaching must be explicit owner intent with scope: authoritative Markdown is indexed, retrieved, opened at its source, and hash-checked before use.
The owner can replace or revoke a practice. Imported material cannot activate a practice or expand tools.
Work can be checkpointed without a mandatory wrap-up. Later use must check staleness and source validity.

## Memory and local data
Markdown is authoritative. The derived, replaceable product index is `chief/knowledge/product-index.db` plus its matching manifest; the owner's `brain/.sqlite-mem.db` is separate.
The maintainer preloads every shipped Markdown file into the product index; the user does not need to perform that preload.
Owner data in `brain/`, `journal/`, `team/`, and `chief/learned/`, plus `chief/installed.md` and `chief/capabilities.md`, is untracked and ignored. Ignoring these files does not back them up.

## Backup, update, and removal
Close writers and make an independent, verified backup before updating or removing an installation.
Review Git updates first and apply only a fast-forward. For ZIP updates, extract into a new folder and copy only owner data, retaining the new matching product index and manifest. Never partially overlay a product installation.
Delete only the chosen folder after backup. Provider and sync copies are separate and must be managed separately.
The update removes the formerly tracked `brain/me.md.bak`; a Git merge would delete that working-tree file. Older installations must use the [legacy new-folder migration](../chief/manual/upgrade.md#legacy-installations-migrate-into-a-new-folder), preserving all owner bytes, rather than pulling this deletion.

## Current testing matrix and limits
| Platform | Finite evidence | Limits |
| --- | --- | --- |
| Linux x86-64 | Prior CLI, proxy, and interactive checks. | Finite checks do not prove unattended behavior or human acceptance. |
| Windows x64 | Git Bash/native Python setup: 9.555 seconds; sourced product and owner semantic checks; verified closed byte and junction backups; update preservation. | No native Windows agent UI proof. |
| M5 macOS arm64 | Setup: 3.475 seconds; preloaded product index; sourced product and owner semantic checks. | No native Mac agent UI proof. |
These three platforms form the current public testing matrix. Intel Mac and Linux ARM remain unverified and unsupported for V1.
There is no uncoached non-Lee human proof. These observations do not establish a setup-time guarantee, human acceptance, or tagged release.
