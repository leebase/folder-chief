#!/usr/bin/env python3
"""Oracle test for Folder Chief product Markdown index and verification.

Fixture policy: disposable storage lives inside the Folder Chief folder
(ignored `.trash/`), copies only the tracked/staged product Markdown
inventory plus the required scripts and binary, and is always cleaned up.
Owner data (brain/, journal/, team/, chief/learned/, secrets, untracked
files, .git) is never copied.

Modes:
  (default)        full disposable-fixture oracle: build, verification, mutation
                   and packaging checks, ending in the shared semantic assertion.
  --semantic-only  finite oracle against the existing prebuilt product DB and the
                   authoritative Markdown: runs the shared real-recall assertion
                   plus one negative control, and never rebuilds an index.
"""
import argparse, hashlib, importlib.util, json, os, shutil, sqlite3, subprocess, sys, time, zipfile

spec = importlib.util.spec_from_file_location("bpi", os.path.join(os.path.dirname(__file__), "build-product-index.py"))
bpi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bpi)

# Paraphrased semantic queries that must cite the authoritative document,
# verified against the actual Markdown source on disk. Each query names a
# different authority file: a degenerate search that always returns the same
# unrelated page cannot satisfy both.
SEMANTIC_EXPECTATIONS = (
    ('how are competing memory claims resolved',
     'chief/manual/memory.md', 'memory-precedence-authority-hierarchy'),
    ('how do I install sqlite-mem for my operating system',
     'chief/manual/capabilities/sqlite-mem.md', 'first-use-agent-path'),
)


def ask_semantic(root, db_path, binary, query):
    """Ask one paraphrased query through the shipped binary.

    Returns the metadata of the bounded ranked evidence (top 5) and refuses an
    answer that is empty or cites no content at all.
    """
    q_res = subprocess.run([binary, 'ask', '--db', db_path, '--mode', 'semantic', '--query', query],
                           cwd=root, capture_output=True, text=True)
    if q_res.returncode != 0:
        raise AssertionError(f"semantic ask failed for {query!r} (exit {q_res.returncode}): {q_res.stderr.strip()}")
    try:
        data = json.loads(q_res.stdout)
    except json.JSONDecodeError as exc:
        raise AssertionError(f"semantic ask returned unparsable output for {query!r}: {exc}")
    results = data.get('results', [])
    if not results:
        raise AssertionError(f"No results returned for {query!r}: {data}")
    if not results[0].get('content'):
        raise AssertionError(f"semantic ask returned no cited content for {query!r}")
    return [r.get('metadata') or {} for r in results[:5]]


def assert_cited_authority(root, db_path, binary, query, want_path, want_anchor, manifest_path=None, injected_top=None):
    """Require the bounded ranked evidence to cite exactly want_path#want_anchor
    and verify that citation against the authoritative Markdown bytes.

    `injected_top` supplies the ranked evidence directly instead of asking the
    live index, so the citation check can be exercised on a chosen result
    independently of live rank ordering.
    """
    top = ask_semantic(root, db_path, binary, query) if injected_top is None else injected_top
    cited = next((m for m in top if m.get('path') == want_path and m.get('anchor') == want_anchor), None)
    if not cited:
        seen = [(m.get('path'), m.get('anchor')) for m in top]
        raise AssertionError(f"Query {query!r} did not cite {want_path}#{want_anchor}; got {seen}")
    shash = cited.get('source_hash')
    if not shash:
        raise AssertionError(f"Missing source_hash for {want_path}#{want_anchor}")
    cited_file = os.path.join(root, want_path)
    if not os.path.exists(cited_file):
        raise AssertionError(f"Cited file {cited_file} does not exist")
    with open(cited_file, 'rb') as fp:
        raw = fp.read()
    if hashlib.sha256(raw).hexdigest() != shash:
        raise AssertionError(f"Hash mismatch on cited file {want_path}")
    if manifest_path is not None:
        with open(manifest_path, 'r', encoding='utf-8') as fp:
            manifest = json.load(fp).get('files', {})
        if (manifest.get(want_path) or {}).get('sha256') != shash:
            raise AssertionError(f"Cited source hash is not manifest-verified for {want_path}")
    # The expected anchor must be a real heading of the cited source, not a
    # label asserted only by the result metadata.
    parsed = bpi.parse_headings_and_entries(raw.decode('utf-8', errors='replace'), want_path)
    if want_anchor not in {e['anchor'] for e in parsed}:
        raise AssertionError(f"Anchor '{want_anchor}' not found in cited file {want_path}")
    return cited


def assert_unrelated_citation_rejected(root, db_path, binary):
    """Negative control: a well-formed but unrelated citation must be rejected.

    The decoy is a real, active, well-formed index entry (path, anchor and the
    source hash of the authoritative Markdown bytes on disk) that is simply not
    the authority for the query. It is fed straight into
    `assert_cited_authority` as the ranked evidence, so the citation check is
    exercised on a chosen result independently of live rank ordering: the
    decoy need not be retrieved for the matcher itself to be tested, and a
    matcher that accepted any citation-shaped hit fails here even when the
    ranker still behaves.
    """
    query, want_path, want_anchor = SEMANTIC_EXPECTATIONS[0]
    decoy_path, decoy_anchor = SEMANTIC_EXPECTATIONS[1][1], SEMANTIC_EXPECTATIONS[1][2]
    con = sqlite3.connect(db_path)
    try:
        row = con.execute(
            "SELECT h.value FROM memories m "
            "JOIN memory_meta p ON p.memory_id = m.id AND p.key = 'path' "
            "JOIN memory_meta a ON a.memory_id = m.id AND a.key = 'anchor' "
            "JOIN memory_meta h ON h.memory_id = m.id AND h.key = 'source_hash' "
            "WHERE m.status = 'active' AND p.value = ? AND a.value = ?",
            (decoy_path, decoy_anchor)).fetchone()
    except sqlite3.Error as exc:
        raise AssertionError(f"Negative control could not read the index: {exc}")
    finally:
        con.close()
    if not row:
        raise AssertionError(f"Negative control decoy {decoy_path}#{decoy_anchor} is not an active index entry")
    decoy_hash = row[0]
    with open(os.path.join(root, decoy_path), 'rb') as fp:
        if hashlib.sha256(fp.read()).hexdigest() != decoy_hash:
            raise AssertionError(f"Negative control decoy {decoy_path}#{decoy_anchor} does not hash the "
                                 f"current Markdown bytes, so it is not a well-formed citation")
    decoy = {'path': decoy_path, 'anchor': decoy_anchor, 'source_hash': decoy_hash}
    try:
        assert_cited_authority(root, db_path, binary, query, want_path, want_anchor,
                               injected_top=[decoy])
    except AssertionError as exc:
        if 'did not cite' not in str(exc):
            raise AssertionError(f"Negative control failed for an unexpected reason: {exc}")
        print(f"  PASS: well-formed but unrelated citation rejected as not citing the authority "
              f"({decoy_path}#{decoy_anchor} for {query!r} -> {want_path}#{want_anchor}).")
        return
    raise AssertionError(f"Negative control: unrelated citation {decoy_path}#{decoy_anchor} "
                         f"was accepted as {want_path}#{want_anchor} for query {query!r}")


def assert_semantic_evidence(root, db_path, binary, manifest_path=None, negative_control=True):
    """The real semantic recall assertion, shared by every oracle entry point.

    Runs every paraphrased query against (root, db_path) with the shipped
    `binary`, requires the exact authoritative (path, anchor) inside the bounded
    top-5 ranked evidence, verifies the cited Markdown bytes (source hash,
    optionally cross-checked against a manifest) and that the anchor is a real
    heading of that file, then rejects one well-formed but unrelated citation
    fed directly to the checker.
    """
    root = os.path.abspath(root)
    if not os.path.isabs(db_path): db_path = os.path.join(root, db_path)
    if not os.path.isabs(binary): binary = os.path.join(root, binary)
    for query, want_path, want_anchor in SEMANTIC_EXPECTATIONS:
        assert_cited_authority(root, db_path, binary, query, want_path, want_anchor, manifest_path=manifest_path)
        print(f"  PASS: cited authoritative source opened and verified ({want_path}#{want_anchor}).")
    if negative_control:
        assert_unrelated_citation_rejected(root, db_path, binary)


def semantic_only(root, bin_path):
    """Finite oracle: real semantic assertions on the existing prebuilt index.

    Never rebuilds an index: it only reads the shipped DB and the authoritative
    Markdown, and it fails if the prebuilt DB bytes change underneath it.
    """
    db_path = os.path.join(root, 'chief', 'knowledge', 'product-index.db')
    if not os.path.exists(db_path):
        sys.exit(f"Blocker: {db_path} not found. --semantic-only never rebuilds an index; "
                 f"build it first with scripts/build-product-index.py.")
    with open(db_path, 'rb') as fp:
        before = hashlib.sha256(fp.read()).hexdigest()
    started = time.monotonic()
    try:
        assert_semantic_evidence(root, db_path, bin_path)
    except AssertionError as exc:
        sys.exit(f"FAIL semantic-only: {exc}")
    with open(db_path, 'rb') as fp:
        after = hashlib.sha256(fp.read()).hexdigest()
    if before != after:
        sys.exit(f"FAIL semantic-only: the prebuilt product index changed during the oracle "
                 f"({before[:12]} -> {after[:12]}).")
    print(f"Semantic-only oracle passed against the unchanged prebuilt index "
          f"({db_path}, {time.monotonic() - started:.2f}s, no rebuild).")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--semantic-only', action='store_true',
                        help='run only the real semantic recall assertions against the existing '
                             'prebuilt product DB and authoritative Markdown; never rebuilds an index')
    args = parser.parse_args()

    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    bin_path = os.path.join(root, 'bin', 'sqlite-mem')
    if not os.path.exists(bin_path):
        sys.exit(f"Blocker: {bin_path} not found. Run scripts/setup-sqlite-mem.sh first.")

    if args.semantic_only:
        return semantic_only(root, bin_path)

    fixture_root = os.path.join(root, '.trash', 'product-index-fixture')
    if os.path.exists(fixture_root): shutil.rmtree(fixture_root)
    os.makedirs(fixture_root)
    try:
        print("[*] Setting up disposable test repository inside the project folder...")
        work_dir = os.path.join(fixture_root, 'repo')
        os.makedirs(work_dir)
        out = subprocess.check_output(['git', '-C', root, 'ls-files', '--cached', '--exclude-standard', '--', '*.md'], text=True)
        product_files = bpi.filter_markdown_files(root, [line.strip() for line in out.splitlines() if line.strip()])
        if not product_files: sys.exit("Blocker: no tracked/staged product Markdown found in source checkout.")
        for f in product_files:
            dst = os.path.join(work_dir, f)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(os.path.join(root, f), dst)
        os.makedirs(os.path.join(work_dir, 'scripts'), exist_ok=True)
        for s in ('build-product-index.py', 'verify-product-index.py'):
            shutil.copy2(os.path.join(root, 'scripts', s), os.path.join(work_dir, 'scripts', s))
        os.makedirs(os.path.join(work_dir, 'bin'), exist_ok=True)
        dst_bin = os.path.join(work_dir, 'bin', 'sqlite-mem')
        try: os.link(bin_path, dst_bin)
        except OSError: shutil.copy2(bin_path, dst_bin)
        # Fixture acts as a tracked/staged checkout so the build and verifier
        # exercise the Git inventory path (no untracked files staged).
        subprocess.run(['git', 'init', '-q'], cwd=work_dir, check=True)
        subprocess.run(['git', 'add', '-A'], cwd=work_dir, check=True)

        db_path = os.path.join(work_dir, 'chief', 'knowledge', 'product-index.db')
        manifest_path = os.path.join(work_dir, 'chief', 'knowledge', 'manifest.json')

        # 1. Complete positive build and verify
        print("[1/6] Running positive complete build and verification...")
        subprocess.run([sys.executable, 'scripts/build-product-index.py', '--root', work_dir, '--db', db_path, '--manifest', manifest_path, '--bin', dst_bin], cwd=work_dir, check=True)
        res = subprocess.run([sys.executable, 'scripts/verify-product-index.py', '--root', work_dir, '--db', db_path, '--manifest', manifest_path], cwd=work_dir, capture_output=True, text=True)
        if res.returncode != 0:
            sys.exit(f"FAIL 1: Verification failed on clean build:\n{res.stderr}\n{res.stdout}")
        print("  PASS: Complete build and manifest verified.")

        # 2. Paraphrased semantic queries that must cite the authoritative
        #    document, verified against the actual Markdown source on disk.
        #    Shared with --semantic-only mode and the platform bundle oracle so
        #    the same real assertions run everywhere: a degenerate search that
        #    always returns the same unrelated page cannot satisfy both, and one
        #    unrelated but syntactically valid citation is rejected.
        print("[2/6] Testing semantic queries with cited authoritative sources opened...")
        try:
            assert_semantic_evidence(work_dir, db_path, dst_bin, manifest_path=manifest_path)
        except AssertionError as exc:
            sys.exit(f"FAIL 2: {exc}")

        # 3. Owner-added untracked Markdown must be ignored (recall preserved)
        print("[3/6] Testing that owner-added untracked Markdown is ignored...")
        owner_md = os.path.join(work_dir, 'owner-personal-notes.md')
        with open(owner_md, 'w', encoding='utf-8') as fp: fp.write("# Owner private notes\n\nUntracked owner data outside the product boundary.\n")
        res_untracked = subprocess.run([sys.executable, 'scripts/verify-product-index.py', '--root', work_dir, '--db', db_path, '--manifest', manifest_path], cwd=work_dir, capture_output=True, text=True)
        if res_untracked.returncode != 0:
            sys.exit(f"FAIL 3: Verifier rejected owner-added untracked Markdown:\n{res_untracked.stderr}\n{res_untracked.stdout}")
        os.makedirs(os.path.join(work_dir, 'brain'), exist_ok=True)
        with open(os.path.join(work_dir, 'brain', 'owner-brain-note.md'), 'w', encoding='utf-8') as fp:
            fp.write("# Owner brain note\n")
        res_untracked2 = subprocess.run([sys.executable, 'scripts/verify-product-index.py', '--root', work_dir, '--db', db_path, '--manifest', manifest_path], cwd=work_dir, capture_output=True, text=True)
        if res_untracked2.returncode != 0:
            sys.exit(f"FAIL 3: Verifier rejected owner-added untracked Markdown in brain/:\n{res_untracked2.stderr}\n{res_untracked2.stdout}")
        print("  PASS: Owner-added untracked Markdown ignored without recall failure.")

        # 4. One changed Markdown file
        print("[4/6] Testing detection of changed Markdown file...")
        target_md = os.path.join(work_dir, 'docs', 'START-HERE.md')
        with open(target_md, 'rb') as fp: orig_bytes = fp.read()
        with open(target_md, 'ab') as fp: fp.write(b"\n<!-- mutation test -->\n")
        res_mut = subprocess.run([sys.executable, 'scripts/verify-product-index.py', '--root', work_dir, '--db', db_path, '--manifest', manifest_path], cwd=work_dir, capture_output=True, text=True)
        if res_mut.returncode == 0: sys.exit("FAIL 4: Verifier accepted mutated Markdown file!")
        with open(target_md, 'wb') as fp: fp.write(orig_bytes)
        print("  PASS: Mutated Markdown successfully detected and rejected.")

        # 5. One removed index entry
        print("[5/6] Testing detection of removed index entry...")
        con = sqlite3.connect(db_path)
        cur = con.cursor()
        cur.execute("SELECT id, source FROM memories WHERE status='active' LIMIT 1")
        row = cur.fetchone()
        cur.execute("UPDATE memories SET status='superseded' WHERE id=?", (row[0],))
        con.commit()
        con.close()
        res_del = subprocess.run([sys.executable, 'scripts/verify-product-index.py', '--root', work_dir, '--db', db_path, '--manifest', manifest_path], cwd=work_dir, capture_output=True, text=True)
        if res_del.returncode == 0: sys.exit("FAIL 5: Verifier accepted missing active index entry!")
        print(f"  PASS: Removed index entry ({row[1]}) successfully detected and rejected.")
        # Restore the entry (targeted update, not a second full build) so the
        # ZIP test below starts from a complete active index.
        con = sqlite3.connect(db_path)
        con.execute("UPDATE memories SET status='active' WHERE id=?", (row[0],))
        con.commit(); con.close()

        # 6. ZIP verification: clean ZIP accepted, extra distributed Markdown rejected
        print("[6/6] Testing ZIP verification byte checks...")
        with open(manifest_path, 'r', encoding='utf-8') as fp: manifest = json.load(fp).get("files", {})
        zip_path = os.path.join(work_dir, 'product.zip')
        with zipfile.ZipFile(zip_path, 'w') as zf:
            for f in sorted(manifest):
                zf.write(os.path.join(work_dir, f), 'folder-chief/' + f)
        res_zip = subprocess.run([sys.executable, 'scripts/verify-product-index.py', '--root', work_dir, '--db', db_path, '--manifest', manifest_path, '--zip', zip_path], cwd=work_dir, capture_output=True, text=True)
        if res_zip.returncode != 0:
            sys.exit(f"FAIL 6: Verifier rejected clean ZIP release:\n{res_zip.stderr}\n{res_zip.stdout}")
        # Git ZIP's one safe relative alias is accepted; altered and Markdown
        # symlinks are rejected without following either target.
        clean_zip = os.path.join(work_dir, 'clean-product.zip')
        shutil.copyfile(zip_path, clean_zip)
        def add_link(path, name, target):
            info = zipfile.ZipInfo('folder-chief/' + name)
            info.create_system = 3
            info.external_attr = (0o120777 << 16)
            with zipfile.ZipFile(path, 'a') as zf: zf.writestr(info, target)
        add_link(zip_path, '.gemini/skills', '../.claude/skills')
        exact_alias = subprocess.run([sys.executable, 'scripts/verify-product-index.py', '--root', work_dir, '--db', db_path, '--manifest', manifest_path, '--zip', zip_path], cwd=work_dir, capture_output=True, text=True)
        if exact_alias.returncode != 0: sys.exit(f"FAIL 6: Exact Git alias rejected: {exact_alias.stderr}")
        malicious_zip = os.path.join(work_dir, 'malicious-alias.zip')
        shutil.copyfile(clean_zip, malicious_zip)
        add_link(malicious_zip, '.gemini/skills', '../../../outside')
        bad_alias = subprocess.run([sys.executable, 'scripts/verify-product-index.py', '--root', work_dir, '--db', db_path, '--manifest', manifest_path, '--zip', malicious_zip], cwd=work_dir, capture_output=True, text=True)
        if bad_alias.returncode == 0 or 'Symlink rejected in ZIP: .gemini/skills' not in bad_alias.stderr:
            sys.exit(f"FAIL 6: Malicious alias not rejected: {bad_alias.stderr}")
        md_zip = os.path.join(work_dir, 'markdown-symlink.zip')
        shutil.copyfile(clean_zip, md_zip)
        add_link(md_zip, 'extra-linked.md', '../../../outside.md')
        bad_md = subprocess.run([sys.executable, 'scripts/verify-product-index.py', '--root', work_dir, '--db', db_path, '--manifest', manifest_path, '--zip', md_zip], cwd=work_dir, capture_output=True, text=True)
        if bad_md.returncode == 0 or 'Symlink rejected in ZIP: extra-linked.md' not in bad_md.stderr:
            sys.exit(f"FAIL 6: Markdown symlink not rejected: {bad_md.stderr}")
        with zipfile.ZipFile(zip_path, 'a') as zf:
            zf.writestr('folder-chief/extra-distributed.md', "# Extra distributed file\n\nMust be rejected.\n")
        res_zip_extra = subprocess.run([sys.executable, 'scripts/verify-product-index.py', '--root', work_dir, '--db', db_path, '--manifest', manifest_path, '--zip', zip_path], cwd=work_dir, capture_output=True, text=True)
        if res_zip_extra.returncode == 0: sys.exit("FAIL 6: Verifier accepted extra distributed Markdown in ZIP!")
        if 'Extra file in distribution: extra-distributed.md' not in res_zip_extra.stderr:
            sys.exit(f"FAIL 6: Expected extra-file error, got:\n{res_zip_extra.stderr}")
        print("  PASS: Clean ZIP verified; extra distributed Markdown rejected.")
    finally:
        shutil.rmtree(fixture_root, ignore_errors=True)

    print("\nAll 6 product index oracle tests passed successfully.")

if __name__ == '__main__':
    main()
