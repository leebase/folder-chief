# Folder Chief

Folder Chief is a free AI chief of staff that lives in a folder of files you own. Your already working Claude Code or Codex supplies the underlying agent; Folder Chief packages standing jobs, explicitly taught practices, local recall, and project history, with readable Markdown as the source of truth.

The aim is a useful first result in five minutes. That target has not yet been demonstrated by an uncoached human pilot.

## Try the public testing candidate

The code and documentation on `main` are a **public testing candidate**, not an accepted V1 release or completed human pilot. The historic `VERSION` value `1.0.0` is not a release guarantee.

```bash
git clone https://github.com/leebase/folder-chief.git
cd folder-chief
claude
# or: codex
```

You can also [download the source ZIP](https://github.com/leebase/folder-chief/archive/refs/heads/main.zip), extract it into a new folder, and open Claude Code or Codex there. There are no tagged platform bundles. When updating an existing Chief, follow the [backup and collision-safe update guidance](docs/support.md); do not overlay a ZIP onto your working folder.

You need an already-working, signed-in agent CLI, Python 3, and Bash with curl and archive tools. On Windows, use Git Bash and native Python 3. Chief probes `python3` and `python` for a working interpreter. The agent provider's costs and privacy terms are separate from Chief.

Chief obtains a pinned executable for your platform through normal approval, checks its checksum, and tests actual semantic recall. You do not build indexes yourself. First acquisition needs network access; the local executable and embedding work can then run offline, but a cloud agent still needs its provider connection. If acquisition is denied or fails, affected recall stays inactive, with an honest retry path; Markdown remains available.

## Three ways to start

- **Project Guide:** “Orient me to this project and suggest where to start.” Get a sourced orientation and a practical next step.
- **Decision Partner:** “Help me decide between these options.” Get a recommendation with reasons and tradeoffs; it remains a recommendation until you adopt it.
- **Follow-through Steward:** “Help me sort what is mine, what is waiting, and when to check next.” Get a clear follow-through record. Chief does not monitor in the background or send reminders.

Results are saved as readable, dated Markdown. You can save a checkpoint without wrapping up the conversation. On return, Chief checks relevant sources, hashes, and staleness before relying on earlier work.

## Correct, teach, or change roles

“Fix this answer” corrects the current answer; it does not teach a future practice. Explicit wording such as “For future project summaries, use this format” can retain a scoped Markdown practice. Retained practices use sourced recall and can be replaced or revoked; they never grant extra tool authority.

Ask for a fourth role when needed: “Create an employee who keeps our API examples synchronized with the implementation.” Chief makes a compact custom role in this conversation with its actual scope, access, and checks. It does not launch a separate process or gain new permissions.

[Start here](docs/START-HERE.md) · [Support and safe updates](docs/support.md) · [Testing status](docs/testing-status.md) · [Training video storyboard](docs/user-training-video.md)
