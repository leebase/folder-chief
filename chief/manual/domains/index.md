# Domain packs

A domain pack is reference material that tells Chief how to work carefully in one field and where that field's authoritative sources live. The Advisor job (`chief/jobs/advisor.md`) reads the pack that matches the owner's practice profile in `brain/me.md`; the Researcher job (`chief/jobs/researcher.md`) uses its source map to decide where to look first.

## What a pack is and is not

- A pack is product content. It can be replaced by a product upgrade and contains nothing about the owner.
- A pack is a map, not the territory. It names sources and working habits. It is never cited as the source of a rule: Chief opens the source the pack points to and cites that.
- A pack carries the date it was checked. Laws, forms and web addresses change; an address that no longer works is reported as a gap, not guessed around.
- A pack grants no tools, access or authority, and does not change what the owner is permitted to do.

## Packs in this folder

| Pack | Use it when the practice profile says | File |
|---|---|---|
| Legal work (any place) | the owner's field involves law, contracts, filings or regulated paperwork | [legal.md](legal.md) |
| Illinois real estate | the place is Illinois and the field is real estate | [legal-illinois-real-estate.md](legal-illinois-real-estate.md) |

A place pack is read together with its field pack: Illinois real estate adds a source map to the general legal working habits.

## When no pack matches

The Advisor job still works. Chief follows the job card, asks the owner for the sources they trust, and records them in the practice profile. Nothing in a missing pack is filled in from general model knowledge and presented as checked.

## Adding a pack

Ask Chief: "Help me build a source map for {field} in {place}." Chief runs the Researcher job to find the official sources, opens each one, and writes the result as the owner's own note at `brain/notes/research/`. The owner's trusted sources then go in the practice profile. An owner-built source map lives in `brain/` and survives product upgrades; the files in this directory are maintained with the product.

A pack contributed to the product follows the same shape as the existing ones: scope, how to use it, the working habits or source table, what it does not cover, and the date each entry was last opened.
