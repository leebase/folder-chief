#!/usr/bin/env python3
"""Human-run, read-only comparison of a closed Folder Chief backup."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

SCOPES = ('brain', 'journal', 'team', 'chief/learned',
          'chief/capabilities.md', 'chief/installed.md')
PLACEHOLDERS = frozenset(('brain/inbox/.gitkeep', 'brain/sources/.gitkeep',
    'brain/notes/.gitkeep', 'brain/dashboards/.gitkeep', 'brain/state/.gitkeep',
    'brain/.obsidian/.gitkeep', 'brain/state/commitments/.gitkeep',
    'brain/state/tasks/.gitkeep', 'brain/state/waiting-on/.gitkeep',
    'journal/.gitkeep', 'team/.gitkeep', 'chief/learned/.gitkeep'))


def checked(path):
    info = path.lstat()
    if os.name == 'nt':
        attributes = getattr(info, 'st_file_attributes', None)
        if attributes is None or attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError('unverifiable Windows attributes or reparse point encountered')
    if stat.S_ISLNK(info.st_mode):
        raise ValueError('symlink encountered')
    if not (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode)):
        raise ValueError('special file encountered')
    return info


def inventory(root, whole):
    result = {}

    def visit(path):
        info = checked(path)
        relative = path.relative_to(root).as_posix()
        if stat.S_ISDIR(info.st_mode):
            with os.scandir(path) as entries:
                children = sorted(entry.name for entry in entries)
            for name in children:
                visit(path / name)
        elif whole or relative not in PLACEHOLDERS:
            digest = hashlib.sha256()
            size = 0
            if os.name == 'posix':
                flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
            elif os.name == 'nt' and hasattr(os, 'O_BINARY'):
                flags = os.O_RDONLY | os.O_BINARY
            else:
                raise ValueError('unsupported safe file open')
            with os.fdopen(os.open(path, flags), 'rb') as stream:
                before = os.fstat(stream.fileno())
                if not stat.S_ISREG(before.st_mode):
                    raise ValueError('file type changed during comparison')
                if (before.st_dev, before.st_ino, before.st_size,
                    before.st_mtime_ns, before.st_ctime_ns) != (
                    info.st_dev, info.st_ino, info.st_size,
                    info.st_mtime_ns, info.st_ctime_ns):
                    raise ValueError('file changed during comparison')
                for block in iter(lambda: stream.read(1024 * 1024), b''):
                    digest.update(block)
                    size += len(block)
                after = os.fstat(stream.fileno())
            final = checked(path)
            if any((item.st_dev, item.st_ino, stat.S_IFMT(item.st_mode), item.st_size,
                    item.st_mtime_ns, item.st_ctime_ns) != (
                    before.st_dev, before.st_ino, stat.S_IFMT(before.st_mode), before.st_size,
                    before.st_mtime_ns, before.st_ctime_ns) for item in (after, final)):
                raise ValueError('file changed during comparison')
            if size != after.st_size:
                raise ValueError('file changed during comparison')
            result[relative] = (size, digest.hexdigest())

    for scope in (('.',) if whole else SCOPES):
        path = root
        for part in Path(scope).parts:
            path = path / part
            try:
                checked(path)
            except FileNotFoundError:
                break
        else:
            visit(path)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog=(
        'Close all writers before comparison. Outside-folder reads require normal '
        'harness approval; this tool grants no capabilities or filesystem security boundary.'))
    parser.add_argument('--compare', required=True, type=Path, metavar='PATH',
                        help='owner-selected existing independent backup directory')
    parser.add_argument('--all', action='store_true', help='compare every regular file, including hidden files')
    args = parser.parse_args()
    try:
        root = Path(__file__).absolute().parent.parent
        backup = Path(os.path.abspath(args.compare))
        for base in (root, backup):
            for part in reversed((base, *base.parents)):
                if not stat.S_ISDIR(checked(part).st_mode):
                    raise ValueError('root must be an existing directory')
        root, backup = root.resolve(), backup.resolve()
        if backup == root or root in backup.parents or os.path.samefile(root, backup):
            raise ValueError('backup must be independent of product root')
        original, reference = inventory(root, args.all), inventory(backup, args.all)
        missing, extra = sorted(original.keys() - reference.keys()), sorted(reference.keys() - original.keys())
        changed = sorted(p for p in original.keys() & reference.keys() if original[p] != reference[p])
        equal = not (missing or extra or changed)
        print(json.dumps(dict(counts=dict(root=len(original), compare=len(reference)), equal=equal,
                              missing=missing, extra=extra, changed=changed), separators=(',', ':')))
        return 0 if equal else 1
    except (OSError, ValueError):
        print('{"error":"Comparison failed: inaccessible, unsafe, invalid, or changing filesystem input"}')
        return 2


if __name__ == '__main__':
    sys.exit(main())
