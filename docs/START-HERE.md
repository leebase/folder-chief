# Start Here: Welcome to Folder Chief

Your AI chief of staff works in a folder you own, powered by your existing Claude Code or Codex login. Your context and results stay in inspectable Markdown.

GitHub `main` is a **public testing candidate**, not an accepted V1 release or completed human pilot. The historic `1.0.0` marker does not guarantee a release. See the [README](../README.md) and [testing status](testing-status.md).

## Start with a real job

[Clone Folder Chief or download its source ZIP](../README.md); extract a ZIP into a new folder. Have an already-working, signed-in Claude Code or Codex CLI, Python 3, Bash, curl, and archive tools available. Windows requires Git Bash and native Python 3. Chief probes `python3` and `python` automatically. Provider costs and privacy terms are separate.

```bash
cd folder-chief
claude
# Or launch: codex
```

Choose one of three jobs in the Chief session: decide between options, turn a project into next actions, or organize priorities and follow-ups. Each should leave a dated Markdown result you can open.

Try: “Help me decide whether to fix X or ship Y this week. X affects three customers; Y unblocks Friday’s demo. Recommend a choice and save the reasoning.”

Four further jobs are available in the same conversation: Coach (say “teach me”; Chief asks about your work and teaches the habits of working with AI while doing a real piece of it with you), Researcher (a sourced memo with every finding labelled Verified, Reported, or Unverified), Advisor (careful help in your own field, working from a practice profile you write; Chief is not a licensed professional), and Skill Builder (your own procedure written down, tested, and followed next time). These were added after the September 30 candidate and have not been through a human pilot.

If you are new to AI, start by saying “teach me”. The [tutorial](tutorial/README.md) has seven short lessons to read alongside.

For a custom role, ask Chief in the same conversation. It prepares a compact role with actual scope, access, and checks; it does not start a separate process.

## Memory and returning

Local `sqlite-mem` semantic recall is a first-class setup step: Chief automatically acquires the matching executable, verifies its hash, and probes it through normal tool approval. If a step fails, recall stays inactive; setup reports the failed step and exact retry.

Product and owner indexes are separate, replaceable SQLite recall derived from Markdown. First acquisition needs network access; the local executable and embedding work can run offline afterward, while the cloud agent still needs its provider connection. The local index is derived from Markdown. Chief opens the authoritative source and compares its current hash with the retrieved hash before relying on recall. See the [memory manual](../chief/manual/memory.md).

Chief checkpoints useful work without requiring “wrap.” On return, it checks actual dated sources and distinguishes current observations from stale or unknown state. Open the saved result to inspect what was recorded.

“Fix this answer” corrects the current result. To teach future behavior, say so explicitly: “For future decisions, always include the deadline.” Future teaching keeps its scope and dated history; repetition alone does not approve a rule.

About five minutes to a useful result is a technical target after a working login, including setup on a supported connected host; it is not proof from uncoached human use. The [testing matrix](testing-status.md) records Linux x86-64, Windows x86-64 Git Bash/native Python, and Apple Silicon technical evidence. Native Windows/Mac agent UI journeys and uncoached human use remain unproved. Follow [support and backup guidance](support.md) before updates; never overlay a ZIP onto owner state.
