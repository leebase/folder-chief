#!/usr/bin/env python3
"""Build a native-host release from a clean committed product tree."""
import argparse, hashlib, io, os, platform, re, stat, subprocess, sys, tarfile, tempfile, zipfile
from pathlib import Path, PurePosixPath
ROOT = Path(__file__).resolve().parent.parent
ALIAS = ".gemini/skills"
def product_path(name):
    """Reject committed owner state even when Git would include it in an archive."""
    parts = PurePosixPath(name).parts
    anchors = ("chief/learned journal team").split()
    if name in {p + "/.gitkeep" for p in anchors}:
        return True
    brain_product = {p + "/.gitkeep" for p in (
        "brain/.obsidian brain/dashboards brain/inbox brain/notes brain/sources "
        "brain/state brain/state/commitments brain/state/tasks brain/state/waiting-on").split()}
    if parts[0] == "brain" and name not in brain_product:
        fail(f"committed owner runtime path rejected: {name}")
    if (name in {"brain/me.md", "brain/index.md", "brain/log.md",
                 "team/ROSTER.md", "chief/installed.md", "chief/capabilities.md",
                 ".claude/settings.local.json", ".claude/scheduled_tasks.lock"}
            or parts[0] in {"journal", "team", "scratch", ".trash", "secrets",
                            ".sqlite-mem", ".git", ".codex"}
            or name.startswith(("chief/learned/", ".claude/worktrees/"))
            or any(p.startswith(".env") or p.endswith((".secret", ".token", ".pem", ".key"))
                   for p in parts)
            or name.endswith((".db", ".db-wal", ".db-shm", ".db-journal")) and
               name != "chief/knowledge/product-index.db"):
        fail(f"committed owner runtime path rejected: {name}")
    return True
def run(args, cwd=ROOT, **kwargs):
    return subprocess.run(args, cwd=cwd, check=True, **kwargs)
def fail(message):
    raise ValueError(message)
def host_name():
    system, machine = platform.system(), platform.machine().lower()
    hosts = {("Linux", "x86_64"): "linux-x86_64-musl",
             ("Linux", "aarch64"): "linux-aarch64-musl",
             ("Darwin", "x86_64"): "macos-x86_64",
             ("Darwin", "arm64"): "macos-aarch64"}
    if system == "Windows": fail("Windows is unsupported")
    if (system, machine) not in hosts: fail(f"unsupported host: {system} {machine}")
    return hosts[system, machine]
def safe_name(name):
    path = PurePosixPath(name)
    if (not name or name.startswith("/") or "\\" in name or
            any(p in ("", ".", "..") for p in name.split("/")) or
            path.as_posix() != name):
        fail(f"unsafe archive path: {name!r}")
def committed_files(stage):
    tar = run(["git", "archive", "--format=tar", "HEAD"], stdout=subprocess.PIPE).stdout
    files = {}
    seen = set()
    with tarfile.open(fileobj=io.BytesIO(tar)) as archive:
        for member in archive:
            name = member.name.rstrip("/") if member.isdir() else member.name
            safe_name(name)
            if name in seen: fail(f"duplicate archive name: {name}")
            seen.add(name)
            if member.isdir():
                continue
            product_path(name)
            if member.issym():
                target = member.linkname
                if name != ALIAS or target != "../.claude/skills":
                    fail(f"symlink rejected: {name}")
                data = target.encode()
            elif member.isfile():
                data = archive.extractfile(member).read()
            else:
                fail(f"special archive entry rejected: {name}")
            if name == "bin/sqlite-mem" or name.startswith("bin/"):
                fail(f"committed binary rejected: {name}")
            files[name] = (data, member.mode, member.issym())
    for name, (data, mode, symlink) in files.items():
        dest = stage / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if symlink:
            dest.symlink_to(data.decode())
        else:
            dest.write_bytes(data)
            dest.chmod(mode & 0o777)
    return files
def check_binary(path, host):
    data = path.read_bytes()[:20]
    if host.startswith("linux-"):
        machine = 62 if "x86_64" in host else 183
        if data[:4] != b"\x7fELF" or data[4] != 2 or int.from_bytes(data[18:20], "little") != machine:
            fail(f"installed binary does not match {host}")
    elif data[:4] not in (b"\xcf\xfa\xed\xfe", b"\xfe\xed\xfa\xcf"):
        fail(f"installed binary does not match {host}")
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", help="assert the native host; unsupported or mismatched values fail")
    args = parser.parse_args()
    host = host_name()
    if args.host and args.host != host:
        fail(f"unsupported or non-native host: {args.host}")
    if run(["git", "status", "--porcelain=v1", "--untracked-files=all"],
           stdout=subprocess.PIPE).stdout.strip():
        fail("product tree is dirty (tracked or nonignored untracked files)")
    version_text = run(["git", "show", "HEAD:chief/VERSION"], stdout=subprocess.PIPE).stdout.decode()
    match = re.search(r"^version: ([0-9]+\.[0-9]+\.[0-9]+)$", version_text, re.M)
    if not match:
        fail("committed chief/VERSION lacks a safe version")
    name = f"folder-chief-{match.group(1)}-{host}.zip"
    output = ROOT / "scratch" / "platform-bundles"
    if output.exists():
        fail(f"output already exists: {output}")
    (ROOT / "scratch").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="platform-stage-", dir=ROOT / "scratch") as temp:
        stage = Path(temp) / "product"
        stage.mkdir()
        files = committed_files(stage)
        run([sys.executable, "scripts/verify-product-index.py"], cwd=stage,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        run(["bash", "scripts/setup-sqlite-mem.sh", "--force", host], cwd=stage)
        binary = stage / "bin/sqlite-mem"
        check_binary(binary, host)
        run([str(binary), "info", "--db", "chief/knowledge/product-index.db", "--verify"], cwd=stage)
        publish = Path(temp) / "publish"
        publish.mkdir()
        payload = publish / name
        with zipfile.ZipFile(payload, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for path, (data, mode, symlink) in sorted(files.items()):
                info = zipfile.ZipInfo(path)
                info.create_system = 3
                info.external_attr = ((stat.S_IFLNK if symlink else stat.S_IFREG) | (mode & 0o777)) << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                zf.writestr(info, data)
            info = zipfile.ZipInfo("bin/sqlite-mem")
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o755) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, binary.read_bytes())
        run([sys.executable, "scripts/verify-product-index.py", "--zip", str(payload)],
            cwd=stage, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        digest = hashlib.sha256(payload.read_bytes()).hexdigest()
        sidecar = publish / (name + ".sha256")
        sidecar.write_text(f"{digest}  {name}\n")
        os.replace(publish, output)
    print(output / name)
    print(output / (name + ".sha256"))
if __name__ == "__main__":
    try:
        main()
    except (ValueError, subprocess.CalledProcessError, OSError, tarfile.TarError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
