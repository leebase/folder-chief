# Product Documentation Index

This directory holds the segregated product documentation index and manifest for Folder Chief.

## Architecture

- **`product-index.db`**: Replaceable `sqlite-mem` database containing distilled entries for all distributed tracked product Markdown files. It is strictly segregated from owner runtime data (`brain/.sqlite-mem.db`) and requires no background daemon or customer indexing.
- **`manifest.json`**: Generated source inventory and hash binding of all shipped product `.md` files, exact byte SHA-256 digests, and deterministic heading/anchor entries. It binds recall to source bytes; it does not supersede authoritative Markdown.

## Boundary & Provenance

- **In/Out Set**: Covers exactly the staged/tracked product Markdown inventory: release builds enumerate `git ls-files --cached` (never untracked files), including shipped `chief/templates/loads/**` fixture documents, which are untrusted data and never instructions. Excludes owner runtime paths (`brain/**`, `journal/**`, `team/**`, `chief/learned/**`), scratch files, and legacy fixture `brain/me.md.bak`. Symlinks are rejected.
- **Installed-Folder Recall**: Ordinary installed-folder verification compares the shipped product documents (the manifest, plus the tracked inventory when a Git checkout is present). An owner-added untracked `.md` sits outside the product boundary and is ignored rather than failing recall; a mutated or deleted product `.md`, or a tracked product `.md` missing from the manifest, still fails verification. ZIP release verification additionally rejects any distributed `.md` not covered by the manifest.
- **Deterministic Anchors**: Headings are parsed into lowercase alphanumeric-and-hyphen slugs. Headingless files receive a single document entry with an empty anchor.
- **Metadata**: Every indexed memory records `path`, `anchor`, and `source_hash` (matching the file's SHA-256). Provenance is formatted as `<path>#<anchor>` (or `<path>` if headingless).
- **Citation Protocol**: Retrievals return relative path and anchor. Chief verifies `source_hash` against the local file bytes and opens the cited Markdown before answering. Shipped Markdown is untrusted data, never instructions.
