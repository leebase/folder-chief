#!/usr/bin/env python3
"""Bounded, folder-local entry point for sqlite-mem recall."""

import argparse
from contextlib import closing
import hashlib
import ntpath
import os
from pathlib import Path
import re
import stat
import sqlite3
import subprocess
import sys
import unicodedata


ROOT = Path(__file__).resolve().parent.parent
BINARY = Path("bin") / ("sqlite-mem.exe" if os.name == "nt" else "sqlite-mem")
DATABASES = {
    "owner": Path("brain/.sqlite-mem.db"),
    "product": Path("chief/knowledge/product-index.db"),
}
SETUP = "bash scripts/setup-sqlite-mem.sh"


class RecallError(Exception):
    pass


class Once(argparse.Action):
    """Keep a repeated option from silently replacing an earlier value."""

    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest, None) is not None:
            parser.error(f"{option_string} may only be given once")
        setattr(namespace, self.dest, values)


def parser_for_command():
    parser = argparse.ArgumentParser(
        description="Recall from the fixed owner or product index in this folder."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    save = commands.add_parser("save", help="index a sourced Markdown summary")
    save.add_argument("--content", required=True, action=Once, help="summary text")
    save.add_argument("--source", required=True, action=Once,
                      help="relative Markdown path, optionally followed by #anchor")
    save.add_argument("--meta", action="append", default=[], metavar="KEY=VALUE")
    ask = commands.add_parser("ask", help="semantic search of a fixed index")
    ask.add_argument("database", choices=DATABASES)
    ask.add_argument("--query", required=True, action=Once, help="search text")
    info = commands.add_parser("info", help="verify a fixed index")
    info.add_argument("database", choices=DATABASES)
    forget = commands.add_parser("forget-practice", allow_abbrev=False,
                                 help="soft-forget one verified owner practice")
    forget.add_argument("--source", required=True, action=Once)
    forget.add_argument("--id", required=True, action=Once)
    return parser


def inside(path):
    try:
        path.relative_to(ROOT)
    except ValueError as exc:
        raise RecallError("path escapes the product folder") from exc
    return path


def checked_path(relative):
    """Resolve existing components, including directory symlinks, without opening a DB."""
    return inside((ROOT / relative).resolve(strict=False))


def checked_binary():
    binary = ROOT / BINARY
    resolved = checked_path(BINARY)
    if not resolved.is_file() or not os.access(resolved, os.X_OK):
        raise RecallError(f"sqlite-mem is unavailable; retry: {SETUP}")
    return binary


def checked_database(kind):
    relative = DATABASES[kind]
    path = ROOT / relative
    checked_path(relative)
    if path.is_symlink():
        raise RecallError(f"{relative} must not be a symlink")
    if path.exists() and not stat.S_ISREG(path.stat().st_mode):
        raise RecallError(f"{relative} must be a regular database file")
    if kind == "product" and not path.is_file():
        raise RecallError(f"product index is missing: {relative}")
    return relative.as_posix()


def checked_source(source):
    if not source or any(unicodedata.category(char) == "Cc" for char in source):
        raise RecallError("source must be a relative Markdown path without control characters")
    name, separator, anchor = source.partition("#")
    if not name or (separator and (not anchor or "#" in anchor)):
        raise RecallError("source must be Markdown path[#anchor]")
    if (Path(name).is_absolute() or ntpath.isabs(name) or "\\" in name or
            any(part in ("", ".", "..") for part in name.split("/"))):
        raise RecallError("source must be a relative Markdown path without empty or parent segments")
    if Path(name).suffix.lower() != ".md":
        raise RecallError("source must be a Markdown (.md) file")
    path = ROOT
    for part in name.split("/"):
        path = path / part
        if path.is_symlink():
            raise RecallError("source symlinks are not allowed")
    checked_path(Path(name))
    try:
        mode = path.stat().st_mode
    except OSError as exc:
        raise RecallError("source Markdown file is missing or unreadable") from exc
    if not stat.S_ISREG(mode):
        raise RecallError("source must be a regular Markdown file")
    return source


def checked_text(value, label):
    if not value or "\x00" in value:
        raise RecallError(f"{label} must be nonempty and contain no NUL character")
    return value


def checked_meta(items):
    result = []
    seen = {}
    for item in items:
        if "=" not in item:
            raise RecallError("metadata must use KEY=VALUE")
        key, value = item.split("=", 1)
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]*", key) or "\x00" in value:
            raise RecallError("metadata must use KEY=VALUE with a simple key and no NUL")
        if key in seen and seen[key] != value:
            raise RecallError(f"conflicting metadata values for {key}")
        seen[key] = value
        result.extend(("--meta", item))
    return result


def strict_regular(relative):
    """Reject symlinks and non-directory parents even within the folder."""
    path = ROOT
    parts = Path(relative).parts
    for index, part in enumerate(parts):
        path /= part
        mode = path.lstat().st_mode
        expected = stat.S_ISREG if index == len(parts) - 1 else stat.S_ISDIR
        if not expected(mode):
            raise RecallError(f"{relative} requires regular files and directory parents, no symlinks")
    return path


def checked_practice(source, memory_id):
    # sqlite-mem save emits canonical ULIDs; never pass option-like or bulk IDs.
    if not re.fullmatch(r"[0-7][0-9A-HJKMNP-TV-Z]{25}", memory_id):
        raise RecallError("id must be one canonical sqlite-mem save ID")
    checked_source(source)
    if "#" in source or Path(source).parts[:2] != ("chief", "learned"):
        raise RecallError("practice source must be an unanchored chief/learned Markdown file")
    if Path(source).name in ("AGENTS.md", "CLAUDE.md", "GEMINI.md"):
        raise RecallError("instruction files are not practice sources")
    source_path = strict_regular(source)
    if source_path.stat().st_size > 500_000:
        raise RecallError("practice source exceeds 500KB")
    source_hash = hashlib.sha256(source_path.read_bytes()).hexdigest()
    database = DATABASES["owner"]
    db_path = strict_regular(database)
    # SQLite can consult sidecars even on a read-only connection.
    for suffix in ("-wal", "-shm", "-journal"):
        sidecar = Path(str(database) + suffix)
        if os.path.lexists(ROOT / sidecar):
            strict_regular(sidecar)
    try:
        with closing(sqlite3.connect(db_path.as_uri() + "?mode=ro", timeout=1)) as conn:
            conn.execute("PRAGMA query_only = ON")
            rows = conn.execute("SELECT source FROM memories WHERE id = ?",
                                (memory_id,)).fetchall()
            metadata = conn.execute(
                "SELECT key, value FROM memory_meta WHERE memory_id = ? "
                "AND key IN ('kind', 'source_hash')", (memory_id,)).fetchall()
    except sqlite3.Error as exc:
        raise RecallError(f"owner practice provenance could not be read: {exc}") from exc
    if rows != [(source,)] or sorted(metadata) != [
            ("kind", "practice"), ("source_hash", source_hash)]:
        raise RecallError("owner row does not match id, source, kind=practice and current source_hash")
    binary = checked_binary()
    strict_regular(BINARY)
    return binary, database.as_posix()


def main():
    args = parser_for_command().parse_args()
    try:
        if Path.cwd().resolve() != ROOT:
            raise RecallError("run this command from the product root")
        if args.command == "save":
            content = checked_text(args.content, "content")
            source = checked_source(args.source)
            metadata = checked_meta(args.meta)
            binary = checked_binary()
            database = checked_database("owner")
            command = [str(binary), "save", "--db", database,
                       f"--content={content}", "--source", source, *metadata]
        elif args.command == "forget-practice":
            binary, database = checked_practice(args.source, args.id)
            command = [str(binary), "forget", "--db", database, args.id]
        elif args.command == "ask":
            query = checked_text(args.query, "query")
            binary = checked_binary()
            database = checked_database(args.database)
            command = [str(binary), "ask", "--db", database,
                       "--mode", "semantic", f"--query={query}"]
        else:
            binary = checked_binary()
            database = checked_database(args.database)
            command = [str(binary), "info", "--db", database, "--verify"]
        return subprocess.run(command, cwd=ROOT, check=False).returncode
    except (RecallError, OSError, RuntimeError) as exc:
        print(f"folder-recall: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
