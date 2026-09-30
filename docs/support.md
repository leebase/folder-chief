# Support

Folder Chief files are free and live in your folder. Charges for your existing signed-in Claude Code or Codex subscription, or API use, are separate. Setup creates no accounts, service, or model router.

Support is best-effort small-product support for actually verified hosts and harnesses: no enterprise SLA, required paid consulting, or telemetry.

Finite technical evidence covers Linux x86-64 previous CLI/proxy/interactive runs; Windows x86-64 Git Bash/native Python automatic acquisition (9.555 seconds), product/owner semantic source hashes, backup-byte and junction refusals, and an owner-preserving Git update; and M5 Darwin arm64 acquisition (3.475 seconds), prebuilt index verification, and sourced product/owner semantic recall. Native Windows/Mac agent UI journeys and genuinely uncoached non-Lee human use remain unproved. Intel Mac and Linux ARM are unverified and outside supported V1 scope; archive existence is not native proof. See the [testing matrix](testing-status.md). Other harnesses and IDE designs are unvalidated. [Public source ZIP/clone](../README.md) is the acquisition path; the platform builder still refuses Windows, and there are no tagged platform bundles.

## Diagnose in order

1. Confirm the actual working directory and loaded `AGENTS` role.
2. Check provider login and connectivity. Binary/model recall works offline once present; the underlying AI provider may still need network access.
3. Resolve ordinary workspace/tool approval: the owner approves or denies the normal prompt. Do not blanket-allow, change permission configuration, skip approval, or disable the sandbox.
4. Check already-installed Python 3, Bash, curl, and tar on Linux; on macOS, unzip or Python must support archive extraction. Native Windows x64 requires Git Bash, curl, unzip/Python archive support, and native Windows Python 3. Chief automatically probes `python3` then `python` for a working Python 3 and translates all `python3` examples/retries below to that interpreter; a failing WindowsApps alias means use `python`, without owner PATH shims, configuration, or installs.
5. Check the pinned, matching binary download and semantic probe (`bin/sqlite-mem.exe` on Windows; `bin/sqlite-mem` on Linux/macOS). Retry setup:
   `bash scripts/setup-sqlite-mem.sh`
6. Check the prebuilt product manifest, complete Markdown, and hashes. Retry verification:
   `python3 scripts/verify-product-index.py`
   Inspect product information:
   `python3 scripts/folder-recall.py info product`
7. Check the owner-derived database and original Markdown source:
   `python3 scripts/folder-recall.py info owner`

A failed scope remains inactive; Markdown remains available. A source-hash mismatch or open failure cannot ground a material claim. Retry the exact source open and hash check; do not trust a stale index. Users never build indexes manually.

Before updating, close all writers and verify a whole, independent backup, including hidden owner databases and receipts. Inventory and hash owner files; stop on tracked/untracked collisions and preserve both versions. A reviewed fast-forward is permitted only when there are no incoming owner-path changes. Older installs track `brain/me.md.bak`, whose incoming deletion would delete their working-tree file: do not merge it. Follow the [legacy new-folder migration](../chief/manual/upgrade.md#legacy-installations-migrate-into-a-new-folder) instead. For ZIP updates, extract into a new folder, copy approved owner state only after collision checks, compare bytes, and retain the new product index. Never overlay a ZIP or delete owner files as an update step.

If the owner database is missing, ask Chief for bounded source-and-receipt recovery. Do not crawl the whole vault, delete, or overwrite it. See [memory](../chief/manual/memory.md), [backup, move, and recovery](../chief/manual/backup-move-recover.md), [upgrade](../chief/manual/upgrade.md), and [README](../README.md).

Root instructions are not a filesystem sandbox. Provider caches and transcripts follow that provider’s terms; keep secrets out of notes. To remove a workspace, the owner closes writers, verifies a backup, then removes only the chosen folder. Provider copies and sync are separate.

Report only version, OS/architecture, failed command, redacted error, and working directory—never credentials or full owner notes. The owner may optionally open a GitHub issue; Chief does not send it.
