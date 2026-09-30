#!/usr/bin/env python3
"""Verify sqlite-mem product index and manifest against distributed Markdown bytes."""
import argparse, hashlib, importlib.util, json, os, sqlite3, stat, sys, zipfile

spec = importlib.util.spec_from_file_location("bpi", os.path.join(os.path.dirname(__file__), "build-product-index.py"))
bpi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bpi)

def verify(root, manifest_path, db_path, zip_path=None):
    root = os.path.abspath(root)
    manifest_path = os.path.join(root, manifest_path) if not os.path.isabs(manifest_path) else manifest_path
    db_path = os.path.join(root, db_path) if not os.path.isabs(db_path) else db_path
    errors = []

    if not os.path.exists(manifest_path): return [f"Manifest not found: {manifest_path}"]
    try:
        with open(manifest_path, 'r', encoding='utf-8') as fp: manifest = json.load(fp).get("files", {})
    except Exception as e: return [f"Corrupt manifest JSON: {e}"]

    file_bytes = {}
    if zip_path:
        if not os.path.exists(zip_path): return [f"ZIP not found: {zip_path}"]
        with zipfile.ZipFile(zip_path, 'r') as zf:
            names = [i.filename for i in zf.infolist() if not i.is_dir()]
            prefix = (names[0].split("/")[0] + "/") if names and "/" in names[0] and all(n.startswith(names[0].split("/")[0] + "/") for n in names) else ""
            for info in zf.infolist():
                if info.is_dir(): continue
                fn = info.filename[len(prefix):] if prefix and info.filename.startswith(prefix) else info.filename
                if stat.S_IFMT(info.external_attr >> 16) == stat.S_IFLNK:
                    # Git archives the one in-folder Gemini skills alias as a
                    # ZIP symlink. Do not resolve or follow any ZIP symlink.
                    if fn == '.gemini/skills' and zf.read(info) == b'../.claude/skills':
                        continue
                    errors.append(f"Symlink rejected in ZIP: {fn}"); continue
                if fn.endswith('.md') and not any(fn.startswith(x) for x in bpi.EXCLUDES) and fn not in bpi.EXCLUDE_FILES:
                    file_bytes[fn] = zf.read(info)
    else:
        # Installed-folder verification: the manifest is the shipped product
        # set. Every manifest file must exist with matching bytes and heading
        # anchors. A tracked-but-unmanifested file means the manifest is stale
        # and is reported as extra; an owner-added untracked `.md` is outside
        # the product boundary and must not fail verification.
        tracked = None
        if os.path.exists(os.path.join(root, '.git')):
            try: tracked = bpi.find_markdown_files(root, git_only=True)
            except ValueError as e: errors.append(str(e)); tracked = []
        if tracked is None:
            disk_names = set(manifest)
        else:
            disk_names = set(tracked) | set(manifest)
        for f in sorted(disk_names):
            full = os.path.join(root, f)
            if os.path.islink(full):
                errors.append(f"Symlink rejected: {f}"); continue
            if not os.path.isfile(full): continue
            with open(full, 'rb') as fp: file_bytes[f] = fp.read()

    for f in sorted(set(file_bytes) - set(manifest)): errors.append(f"Extra file in distribution: {f}")
    for f in sorted(set(manifest) - set(file_bytes)): errors.append(f"Missing file in distribution: {f}")

    expected_entries = {}
    for f, raw in file_bytes.items():
        actual_sha = hashlib.sha256(raw).hexdigest()
        if f in manifest:
            if actual_sha != manifest[f].get("sha256"):
                errors.append(f"Hash mismatch for {f}: manifest={manifest[f].get('sha256')}, actual={actual_sha}")
            parsed = bpi.parse_headings_and_entries(raw.decode('utf-8', errors='replace'), f)
            if [{"anchor": e["anchor"], "title": e["title"]} for e in parsed] != manifest[f].get("headings", []):
                errors.append(f"Heading mismatch in manifest for {f}")
            seen = set()
            for e in parsed:
                a = e["anchor"]
                if a in seen: errors.append(f"Duplicate expected anchor: {f}#{a}")
                seen.add(a); expected_entries[(f, a)] = actual_sha

    if not os.path.exists(db_path): return errors + [f"Database not found: {db_path}"]

    try:
        con = sqlite3.connect(db_path)
        cur = con.cursor()
        cur.execute("""
            SELECT m.id,
                   MAX(CASE WHEN mm.key='path' THEN mm.value END) as path,
                   MAX(CASE WHEN mm.key='anchor' THEN mm.value END) as anchor,
                   MAX(CASE WHEN mm.key='source_hash' THEN mm.value END) as source_hash
            FROM memories m
            LEFT JOIN memory_meta mm ON m.id = mm.memory_id
            WHERE m.status = 'active'
            GROUP BY m.id
        """)
        actual_db_entries = {}
        for mid, path, anchor, shash in cur.fetchall():
            if path is None or shash is None or anchor is None:
                errors.append(f"Corrupt active memory: id={mid}"); continue
            if (path, anchor) in actual_db_entries:
                errors.append(f"Duplicate active index entry in db: {path}#{anchor}")
            actual_db_entries[(path, anchor)] = shash
        con.close()
    except Exception as e: return errors + [f"Database error: {e}"]

    for (p, a) in sorted(set(actual_db_entries) - set(expected_entries)):
        errors.append(f"Extra index path in db: {p}" if p not in manifest else f"Extra index entry in db: {p}#{a}")
    for (p, a) in sorted(set(expected_entries) - set(actual_db_entries)):
        errors.append(f"Missing active index entry in db: {p}#{a}")
    for key in sorted(set(actual_db_entries) & set(expected_entries)):
        if actual_db_entries[key] != expected_entries[key]:
            errors.append(f"Stale index entry in db: {key[0]}#{key[1]} hash mismatch")

    return errors

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--root', default='.'); p.add_argument('--manifest', default='chief/knowledge/manifest.json')
    p.add_argument('--db', default='chief/knowledge/product-index.db'); p.add_argument('--zip', default=None)
    args = p.parse_args()
    errs = verify(args.root, args.manifest, args.db, args.zip)
    if errs:
        for e in errs: print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    print("Verification succeeded: index and manifest match exact Markdown bytes.")
    sys.exit(0)
