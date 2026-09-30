#!/usr/bin/env python3
"""Build sqlite-mem product index and manifest for tracked Markdown files."""
import argparse, hashlib, json, os, re, subprocess, sys

EXCLUDES = ('brain/', 'journal/', 'team/', 'chief/learned/', 'scratch/', '.git/', '.trash/', '.claude/worktrees/', '.gemini/')
EXCLUDE_FILES = {'chief/installed.md', 'chief/capabilities.md', 'brain/me.md.bak'}

def slugify(text):
    return re.sub(r'\s+', '-', re.sub(r'[^\w\s-]', '', text.lower())).strip('-')

def parse_headings_and_entries(text, path=""):
    lines = text.splitlines()
    headings, in_code = [], False
    for idx, line in enumerate(lines):
        if line.startswith('```'):
            in_code = not in_code; continue
        if in_code: continue
        m = re.match(r'^(#{1,6})\s+(.+)$', line.strip())
        if m:
            title = re.sub(r'\s+#+$', '', m.group(2)).strip()
            headings.append((idx, title, slugify(title)))
    prefix = f"[{path}] " if path else ""
    if not headings:
        b = text.strip()
        body = b[:800].strip() if len(b) > 800 else b
        return [{'anchor': '', 'title': '', 'content': f"{prefix}{body}".strip()}]
    entries = []
    for i, (idx, title, anchor) in enumerate(headings):
        next_idx = headings[i + 1][0] if i + 1 < len(headings) else len(lines)
        body = '\n'.join(lines[idx + 1:next_idx]).strip()
        sec_prefix = f"[{path}#{anchor}] " if path and anchor else prefix
        content = f"{sec_prefix}{title}\n{body}".strip() if body else f"{sec_prefix}{title}".strip()
        if len(content) > 800:
            content = content[:800].rsplit(' ', 1)[0].strip()
        entries.append({'anchor': anchor, 'title': title, 'content': content})
    return entries

def find_markdown_files(root, git_only=False):
    """Enumerate staged/tracked product Markdown.

    In a Git checkout, only files in the index (staged/tracked) are used;
    untracked files are never included, so owner-added untracked `.md`
    files must not enter the product set. Returns None only when git_only
    is True and the root has no usable Git inventory (caller may fall back
    to a filesystem walk of a plain installed folder).
    """
    files = []
    if os.path.exists(os.path.join(root, '.git')):
        try:
            out = subprocess.check_output(['git', 'ls-files', '--cached', '--exclude-standard', '--', '*.md'], cwd=root, text=True)
            files = [line.strip() for line in out.splitlines() if line.strip()]
        except Exception:
            files = None
        if files is not None:
            # A Git checkout never falls back to a walk: only the staged/
            # tracked inventory is eligible, even when it is empty.
            return filter_markdown_files(root, files)
        if git_only:
            return None
        return []
    if git_only:
        return None
    for r, _, fnames in os.walk(root):
        for fn in fnames:
            if fn.endswith('.md'): files.append(os.path.relpath(os.path.join(r, fn), root).replace('\\', '/'))
    return filter_markdown_files(root, files)

def filter_markdown_files(root, files):
    res = []
    for f in sorted(set(files)):
        if not any(f.startswith(x) for x in EXCLUDES) and f not in EXCLUDE_FILES:
            full = os.path.join(root, f)
            if os.path.islink(full): raise ValueError(f"Symlink rejected: {f}")
            if os.path.isfile(full): res.append(f)
    return res

def build(root, db_path, manifest_path, bin_path):
    root = os.path.abspath(root)
    db_path = os.path.join(root, db_path) if not os.path.isabs(db_path) else db_path
    manifest_path = os.path.join(root, manifest_path) if not os.path.isabs(manifest_path) else manifest_path
    bin_path = os.path.join(root, bin_path) if not os.path.isabs(bin_path) else bin_path

    files = find_markdown_files(root)
    manifest = {"schema_version": 1, "files": {}}
    parsed_files = {}

    for f in files:
        with open(os.path.join(root, f), 'rb') as fp: raw = fp.read()
        sha = hashlib.sha256(raw).hexdigest()
        entries = parse_headings_and_entries(raw.decode('utf-8', errors='replace'), f)
        parsed_files[f] = (sha, entries)
        manifest["files"][f] = {"sha256": sha, "headings": [{"anchor": e["anchor"], "title": e["title"]} for e in entries]}

    os.makedirs(os.path.dirname(manifest_path), exist_ok=True)
    with open(manifest_path, 'w', encoding='utf-8') as fp: json.dump(manifest, fp, indent=2)

    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    if os.path.exists(db_path): os.remove(db_path)
    if os.path.exists(bin_path): os.chmod(bin_path, 0o755)

    for f, (sha, entries) in parsed_files.items():
        for e in entries:
            src = f"{f}#{e['anchor']}" if e['anchor'] else f
            cmd = [bin_path, 'save', '--db', db_path, '--content', e['content'], '--source', src,
                   '--meta', f'path={f}', '--meta', f'anchor={e["anchor"]}', '--meta', f'source_hash={sha}']
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    print(f"Built product index: {len(files)} files into {db_path} and {manifest_path}")

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--root', default='.'); p.add_argument('--db', default='chief/knowledge/product-index.db')
    p.add_argument('--manifest', default='chief/knowledge/manifest.json'); p.add_argument('--bin', default='bin/sqlite-mem')
    args = p.parse_args()
    build(args.root, args.db, args.manifest, args.bin)
