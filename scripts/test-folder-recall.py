#!/usr/bin/env python3
"""Finite argv and containment checks for the folder recall wrapper."""

import json
import hashlib
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest


PRODUCT_ROOT = Path(__file__).resolve().parent.parent
WRAPPER = PRODUCT_ROOT / "scripts/folder-recall.py"


class FolderRecallTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="folder-recall-",
                                                      dir=PRODUCT_ROOT / "scratch")
        self.addCleanup(self.temporary.cleanup)
        self.scratch = Path(self.temporary.name)
        self.root = self.scratch / "fixture"
        for folder in ("scripts", "bin", "brain/notes", "chief/knowledge"):
            (self.root / folder).mkdir(parents=True)
        shutil.copyfile(WRAPPER, self.root / "scripts/folder-recall.py")
        (self.root / "brain/notes/example.md").write_text("# Source\n", encoding="utf-8")
        (self.root / "chief/knowledge/product-index.db").write_bytes(b"fixture")
        self.log = self.scratch / "argv.jsonl"
        self.binary = self.root / "bin/sqlite-mem"
        self.binary.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, sys\n"
            "with open(os.environ['RECALL_TEST_LOG'], 'a', encoding='utf-8') as out:\n"
            "    out.write(json.dumps(sys.argv[1:]) + '\\n')\n",
            encoding="utf-8",
        )
        self.binary.chmod(0o755)

    def run_recall(self, *args):
        env = os.environ.copy()
        env["RECALL_TEST_LOG"] = str(self.log)
        return subprocess.run([sys.executable, "scripts/folder-recall.py", *args],
                              cwd=self.root, env=env, capture_output=True, text=True)

    def calls(self):
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text().splitlines()]

    def rejected(self, *args):
        before = self.calls()
        owner_db = self.root / "brain/.sqlite-mem.db"
        db_exists = owner_db.exists()
        db_link = owner_db.is_symlink()
        db_bytes = owner_db.read_bytes() if db_exists else None
        db_target = os.readlink(owner_db) if db_link else None
        result = self.run_recall(*args)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.calls(), before, "rejected input invoked sqlite-mem")
        self.assertEqual(owner_db.exists(), db_exists,
                         "rejected input changed owner database presence")
        self.assertEqual(owner_db.is_symlink(), db_link)
        if db_exists:
            self.assertEqual(owner_db.read_bytes(), db_bytes)
        if db_link:
            self.assertEqual(os.readlink(owner_db), db_target)
        return result

    def test_fixed_routing_and_literal_content(self):
        marker = self.scratch / "shell-executed"
        content = f"literal $(touch {marker}) ; > {marker}"
        source = "brain/notes/example.md#source"
        self.assertEqual(self.run_recall("save", "--content", content,
                                         "--source", source, "--meta", "kind=decision").returncode, 0)
        self.assertEqual(self.run_recall("ask", "owner", "--query", "owner question").returncode, 0)
        self.assertEqual(self.run_recall("ask", "product", "--query", "product question").returncode, 0)
        self.assertEqual(self.run_recall("info", "owner").returncode, 0)
        self.assertEqual(self.run_recall("info", "product").returncode, 0)
        self.assertEqual(self.calls(), [
            ["save", "--db", "brain/.sqlite-mem.db", f"--content={content}",
             "--source", source, "--meta", "kind=decision"],
            ["ask", "--db", "brain/.sqlite-mem.db", "--mode", "semantic",
             "--query=owner question"],
            ["ask", "--db", "chief/knowledge/product-index.db", "--mode", "semantic",
             "--query=product question"],
            ["info", "--db", "brain/.sqlite-mem.db", "--verify"],
            ["info", "--db", "chief/knowledge/product-index.db", "--verify"],
        ])
        self.assertFalse(marker.exists(), "content was interpreted by a shell")

    def test_leading_dash_text_stays_on_fixed_database(self):
        content = "--db=brain/option-probe.db"
        query = "--db=outside.db"
        source = "brain/notes/example.md"
        self.assertEqual(self.run_recall("save", f"--content={content}",
                                         "--source", source).returncode, 0)
        self.assertEqual(self.run_recall("ask", "owner", f"--query={query}").returncode, 0)
        self.assertEqual(self.calls(), [
            ["save", "--db", "brain/.sqlite-mem.db", f"--content={content}",
             "--source", source],
            ["ask", "--db", "brain/.sqlite-mem.db", "--mode", "semantic",
             f"--query={query}"],
        ])
        self.assertFalse((self.root / "brain/option-probe.db").exists())
        self.assertFalse((self.root / "outside.db").exists())

    def test_rejected_arguments_and_sources(self):
        good = "brain/notes/example.md"
        self.rejected("ask", "owner", "--query", "x", "--db", "outside.db")
        self.rejected("save", "--content", "x", "--source", good,
                      "--source", good)
        self.rejected("ask", "owner", "--query", "x", "--query", "y")
        self.rejected("save", "--content", "x", "--source", str(self.root / good))
        self.rejected("save", "--content", "x", "--source", "C:/outside.md")
        self.rejected("save", "--content", "x", "--source", "../outside.md")
        self.rejected("save", "--content", "x", "--source", "brain/../notes.md")
        self.rejected("save", "--content", "x", "--source", "brain//notes/example.md")
        self.rejected("save", "--content", "x", "--source", "brain/notes/exa\x85mple.md")
        self.rejected("save", "--content", "x", "--source", "brain/notes/example.md#")
        self.rejected("save", "--content", "x", "--source", "brain/notes/missing.md")
        self.rejected("save", "--content", "x", "--source", good,
                      "--meta", "kind=decision", "--meta", "kind=task")
        (self.root / "brain/notes/plain.txt").write_text("text", encoding="utf-8")
        self.rejected("save", "--content", "x", "--source", "brain/notes/plain.txt")
        (self.root / "brain/notes/directory.md").mkdir()
        self.rejected("save", "--content", "x", "--source", "brain/notes/directory.md")
        (self.root / "brain/notes/link.md").symlink_to(self.root / good)
        self.rejected("save", "--content", "x", "--source", "brain/notes/link.md")
        (self.scratch / "outside.md").write_text("outside", encoding="utf-8")
        (self.root / "brain/notes/outside.md").symlink_to(self.scratch / "outside.md")
        self.rejected("save", "--content", "x", "--source", "brain/notes/outside.md")
        (self.root / "brain/linked-notes").symlink_to(self.scratch, target_is_directory=True)
        self.rejected("save", "--content", "x", "--source", "brain/linked-notes/outside.md")

    def test_symlinked_db_and_binary_escape(self):
        outside_db = self.scratch / "outside.db"
        outside_db.write_bytes(b"outside")
        fixture_db = self.root / "brain/.sqlite-mem.db"
        if fixture_db.exists():
            self.assertFalse(fixture_db.is_symlink())
            self.assertTrue(fixture_db.is_file())
            fixture_db.unlink()
        fixture_db.symlink_to(outside_db)
        before = self.calls()
        result = self.run_recall("save", "--content", "x",
                                 "--source", "brain/notes/example.md")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.calls(), before)
        self.assertEqual(outside_db.read_bytes(), b"outside")
        (self.root / "brain/.sqlite-mem.db").unlink()
        self.binary.unlink()
        outside_bin = self.scratch / "outside-bin"
        outside_bin.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        outside_bin.chmod(0o755)
        self.binary.symlink_to(outside_bin)
        self.rejected("ask", "owner", "--query", "x")

    def test_database_parent_escape(self):
        (self.root / "brain").rename(self.root / "original-brain")
        (self.root / "brain").symlink_to(self.scratch, target_is_directory=True)
        self.rejected("info", "owner")

    def test_product_database_symlink_escape(self):
        product_db = self.root / "chief/knowledge/product-index.db"
        product_db.unlink()
        product_db.symlink_to(self.scratch / "outside.db")
        self.rejected("ask", "product", "--query", "x")

    def test_missing_binary_gives_setup_retry(self):
        self.binary.unlink()
        result = self.rejected("info", "owner")
        self.assertIn("bash scripts/setup-sqlite-mem.sh", result.stderr)


class ForgetPracticeTest(FolderRecallTest):
    """Pinned memories/memory_meta schema; child is an argv-only fake."""

    ID = "01J00000000000000000000000"
    OTHER = "01J00000000000000000000001"
    SOURCE = "chief/learned/practice-v1.md"

    def setUp(self):
        super().setUp()
        (self.root / "chief/learned").mkdir()
        self.source = self.root / self.SOURCE
        self.source.write_text("# Immutable practice version\n", encoding="utf-8")
        self.digest = hashlib.sha256(self.source.read_bytes()).hexdigest()
        self.db = self.root / "brain/.sqlite-mem.db"
        with sqlite3.connect(self.db) as conn:
            # Column definitions match sqlite-mem src/db/migrations.rs V001_INIT.
            conn.executescript("""
                CREATE TABLE memories (
                  id TEXT PRIMARY KEY, content TEXT NOT NULL,
                  content_hash TEXT NOT NULL, source TEXT, created_at TEXT NOT NULL,
                  status TEXT NOT NULL DEFAULT 'active',
                  superseded_by TEXT REFERENCES memories(id), forgotten_at TEXT);
                CREATE TABLE memory_meta (
                  memory_id TEXT NOT NULL REFERENCES memories(id) ON DELETE CASCADE,
                  key TEXT NOT NULL, value TEXT NOT NULL, PRIMARY KEY(memory_id, key));
            """)
            for memory_id, source, kind in (
                    (self.ID, self.SOURCE, "practice"),
                    (self.OTHER, "brain/notes/example.md", "decision")):
                conn.execute("INSERT INTO memories(id, content, content_hash, source, created_at) "
                             "VALUES (?, 'summary', 'fixture', ?, '2026-09-29')",
                             (memory_id, source))
                conn.executemany("INSERT INTO memory_meta VALUES (?, ?, ?)",
                                 [(memory_id, "kind", kind),
                                  (memory_id, "source_hash", self.digest)])

    def forget(self, *extra, source=None, memory_id=None):
        return self.run_recall("forget-practice", "--source", source or self.SOURCE,
                               "--id", memory_id or self.ID, *extra)

    def blocked(self, *extra, source=None, memory_id=None):
        before = self.calls()
        db_bytes = self.db.read_bytes() if self.db.is_file() else None
        source_bytes = self.source.read_bytes()
        result = self.forget(*extra, source=source, memory_id=memory_id)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.calls(), before, result.stderr)
        self.assertEqual(self.source.read_bytes(), source_bytes)
        if db_bytes is not None:
            self.assertEqual(self.db.read_bytes(), db_bytes)
        return result

    def test_practice_fixed_argv_and_readonly_validation(self):
        before = self.db.read_bytes(), self.source.read_bytes()
        for _ in range(2):
            self.assertEqual(self.forget().returncode, 0)
        self.assertEqual(self.calls(), [["forget", "--db", "brain/.sqlite-mem.db", self.ID]] * 2)
        self.assertEqual((self.db.read_bytes(), self.source.read_bytes()), before)
        with sqlite3.connect(self.db) as conn:
            conn.execute("UPDATE memories SET status='forgotten' WHERE id=?", (self.ID,))
        self.assertEqual(self.forget().returncode, 0, "already forgotten row must permit retry")

    def test_practice_unrelated_unknown_and_mismatched_rows(self):
        self.blocked(memory_id=self.OTHER)
        self.blocked(memory_id="01J00000000000000000000002")
        # A separate forged receipt is irrelevant to actual row provenance.
        (self.root / "chief/learned/receipt.md").write_text(
            f"id: {self.OTHER}\nsource: {self.SOURCE}\nkind: practice\nsource_hash: {self.digest}\n")
        self.blocked(memory_id=self.OTHER)
        for table, field, value in (
                ("memories", "source", "chief/learned/other.md"),
                ("memory_meta", "kind", "decision"),
                ("memory_meta", "source_hash", "0" * 64)):
            with sqlite3.connect(self.db) as conn:
                if table == "memories":
                    conn.execute("UPDATE memories SET source=? WHERE id=?", (value, self.ID))
                else:
                    conn.execute("UPDATE memories SET source=? WHERE id=?", (self.SOURCE, self.ID))
                    conn.execute("UPDATE memory_meta SET value=? WHERE memory_id=? AND key=?",
                                 (value, self.ID, field))
            self.blocked()
            with sqlite3.connect(self.db) as conn:
                conn.execute("UPDATE memory_meta SET value='practice' WHERE memory_id=? AND key='kind'",
                             (self.ID,))
        with sqlite3.connect(self.db) as conn:
            conn.execute("UPDATE memory_meta SET value=? WHERE memory_id=? AND key='source_hash'",
                         (self.digest, self.ID))
        self.source.write_text("Changed immutable bytes\n")
        self.blocked()

    def test_practice_parser_and_path_negatives(self):
        for extra in (("--purge",), ("--restore",), ("--all",), ("--db", "product"),
                      ("product",), ("--id", self.OTHER), ("--source", self.SOURCE),
                      ("--meta", "kind=practice")):
            self.blocked(*extra)
        for memory_id in ("--purge", self.ID + "," + self.OTHER, "x", "' OR 1=1 --"):
            self.blocked(memory_id=memory_id)
        for source in ("brain/notes/example.md", "chief/knowledge/product-index.db",
                       "../outside.md", str(self.source), self.SOURCE + "#practice",
                       "chief//learned/practice-v1.md", "chief/learned/missing.md"):
            self.blocked(source=source)
        result = self.run_recall("forget-practice", "--so", self.SOURCE, "--id", self.ID)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.calls(), [])

    def test_practice_symlinks_and_special_files(self):
        link = self.root / "chief/learned/link.md"
        link.symlink_to(self.source)
        self.blocked(source="chief/learned/link.md")
        link.unlink()
        os.mkfifo(link)
        self.blocked(source="chief/learned/link.md")
        for relative in ("chief/learned", "brain", "bin"):
            path = self.root / relative
            original = path.with_name(path.name + "-original")
            path.rename(original)
            path.symlink_to(original, target_is_directory=True)
            self.blocked()
            path.unlink()
            original.rename(path)
        original = self.db.with_suffix(".original")
        self.db.rename(original)
        self.db.symlink_to(original)
        self.blocked()
        self.db.unlink()
        original.rename(self.db)
        sidecar = Path(str(self.db) + "-wal")
        sidecar.symlink_to(self.source)
        self.blocked()

    def test_practice_partial_setup_and_child_failure(self):
        self.db.unlink()
        self.blocked()
        self.assertFalse(self.db.exists())
        self.db.write_bytes(b"not SQLite")
        self.blocked()
        self.db.unlink()
        with sqlite3.connect(self.db):
            pass
        self.blocked()

    def test_practice_missing_binary_and_exit_propagation(self):
        self.binary.write_text("#!/bin/sh\nexit 7\n")
        self.assertEqual(self.forget().returncode, 7)
        self.binary.chmod(0o644)
        result = self.blocked()
        self.assertIn("bash scripts/setup-sqlite-mem.sh", result.stderr)
        self.binary.unlink()
        result = self.blocked()
        self.assertIn("bash scripts/setup-sqlite-mem.sh", result.stderr)


if __name__ == "__main__":
    unittest.main()
