#!/usr/bin/env python3
"""Finite offline release oracle; all fixtures stay in ignored scratch/."""
import hashlib, importlib.util, json, os, shutil, stat, subprocess, sys, tempfile, traceback, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
_bpi_spec = importlib.util.spec_from_file_location("bpi", ROOT / "scripts" / "build-product-index.py")
bpi = importlib.util.module_from_spec(_bpi_spec)
_bpi_spec.loader.exec_module(bpi)
# The product-index oracle owns the real semantic recall assertion; the bundle
# oracle runs the same function on the ZIP-extracted DB instead of duplicating
# a weaker local check. Loading it only defines functions (its main() is
# guarded), so nothing is built or mutated here.
_tpi_spec = importlib.util.spec_from_file_location("tpi", ROOT / "scripts" / "test-product-index.py")
tpi = importlib.util.module_from_spec(_tpi_spec)
_tpi_spec.loader.exec_module(tpi)
ASSET = "sqlite-mem-linux-x86_64-musl.zip"
MIRROR = Path("/tmp/fc-s1-release/v1.0.0")
def command(args, cwd, env=None, ok=True):
    result = subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True)
    if ok and result.returncode:
        raise AssertionError(f"{args}: {result.stdout}\n{result.stderr}")
    return result
def assert_failed(result, label):
    assert result.returncode, f"{label} unexpectedly succeeded"
def commit(repo, message):
    command(["git", "-c", "user.name=Bundle Test", "-c", "user.email=bundle@example.invalid",
             "commit", "-qm", message], repo)
def source_inventory():
    names = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                           cwd=ROOT, capture_output=True, check=True).stdout.split(b"\0")
    return {os.fsdecode(name) for name in names if name} | {
        "scripts/build-platform-bundle.py", "scripts/test-platform-bundle.py"}
def candidate(path, names):
    path.mkdir()
    for name in sorted(names):
        source, target = ROOT / name, path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.is_symlink():
            target.symlink_to(os.readlink(source))
        else:
            shutil.copy2(source, target)
    command(["git", "init", "-q"], path)
    command(["git", "add", "-f", "-A"], path)
    commit(path, "candidate")
def unpack_checked(bundle, target):
    target.mkdir()
    with zipfile.ZipFile(bundle) as zf:
        infos = zf.infolist()
        names = [info.filename for info in infos]
        assert len(names) == len(set(names)), "duplicate ZIP paths"
        for info in infos:
            assert not info.is_dir() and not info.filename.startswith("/")
            assert all(p not in ("", ".", "..") for p in info.filename.split("/"))
            path = target / info.filename
            path.parent.mkdir(parents=True, exist_ok=True)
            mode = info.external_attr >> 16
            if stat.S_IFMT(mode) == stat.S_IFLNK:
                assert info.filename == ".gemini/skills" and zf.read(info) == b"../.claude/skills"
                path.symlink_to("../.claude/skills")
            else:
                assert stat.S_IFMT(mode) == stat.S_IFREG
                path.write_bytes(zf.read(info))
                path.chmod(mode & 0o777)
    return set(names)
def test():
    if sys.platform != "linux" or os.uname().machine != "x86_64":
        raise AssertionError("finite oracle requires native Linux x86-64")
    archive = MIRROR / ASSET
    if not archive.is_file():
        raise RuntimeError("BLOCKED: genuine offline mirror missing; retry with "
                           "SQLITE_MEM_RELEASE_BASE=file:///tmp/fc-s1-release")
    print(f"Using offline mirror: {archive}", flush=True)
    names = source_inventory()
    (ROOT / "scratch").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="platform-test-", dir=ROOT / "scratch") as temp:
        base = Path(temp)
        repo = base / "candidate"
        candidate(repo, names)
        committed = set(command(["git", "ls-tree", "-r", "--name-only", "HEAD"], repo).stdout.splitlines())
        assert committed == names, "candidate inventory differs from source selection"
        env = {**os.environ, "SQLITE_MEM_RELEASE_BASE": "file:///tmp/fc-s1-release"}
        build = [sys.executable, "scripts/build-platform-bundle.py"]
        result = command(build, repo, env)
        paths = [Path(s) for s in result.stdout.splitlines()[-2:]]
        assert len(paths) == 2 and all(p.is_file() for p in paths)
        bundle, sidecar = paths
        digest, filename = sidecar.read_text().split()
        assert filename == bundle.name and digest == hashlib.sha256(bundle.read_bytes()).hexdigest()
        extracted = base / "extracted"
        inventory = unpack_checked(bundle, extracted)
        assert inventory == committed | {"bin/sqlite-mem"}, "ZIP inventory mismatch"
        assert not any((p.startswith(("journal/", "team/", "scratch/", ".trash/", ".git/"))
                        and p not in ("journal/.gitkeep", "team/.gitkeep"))
                       or p in ("brain/me.md", "brain/index.md", "brain/log.md", "chief/capabilities.md",
                                "chief/installed.md") for p in inventory)
        binary = extracted / "bin/sqlite-mem"
        assert os.access(binary, os.X_OK)
        assert binary.read_bytes()[:4] == b"\x7fELF"
        assert int.from_bytes(binary.read_bytes()[18:20], "little") == 62
        with zipfile.ZipFile(archive) as release:
            members = [n for n in release.namelist() if n.endswith("/sqlite-mem") or n == "sqlite-mem"]
            assert len(members) == 1 and binary.read_bytes() == release.read(members[0]), "binary identity mismatch"
        command([sys.executable, "scripts/verify-product-index.py"], extracted)
        command([str(binary), "info", "--db", "chief/knowledge/product-index.db", "--verify"], extracted)
        # Real semantic recall, asserted by the shared product-index oracle
        # function against the ZIP-extracted DB and the shipped Markdown
        # (hash-, manifest- and heading-verified), plus its negative control.
        tpi.assert_semantic_evidence(extracted, "chief/knowledge/product-index.db", str(binary),
                                     manifest_path=extracted / "chief/knowledge/manifest.json")
        print("PASS: sidecar, exact inventory, native binary, index, and cited semantic queries", flush=True)
        bundle.unlink(); sidecar.unlink(); bundle.parent.rmdir()
        source = repo / "chief/manual/what-i-am.md"
        source.write_bytes(source.read_bytes() + b"\nCommitted change without a rebuilt manifest.\n")
        command(["git", "add", "chief/manual/what-i-am.md"], repo)
        commit(repo, "stale manifest")
        assert_failed(command(build, repo, env, ok=False), "changed committed Markdown"); assert not bundle.parent.exists()
        print("PASS: changed committed Markdown blocks packaging", flush=True)
        command(["git", "reset", "--hard", "HEAD~1"], repo)
        added = repo / "chief/manual/new-product-page.md"
        added.write_text("# Newly committed product page\n")
        command(["git", "add", str(added.relative_to(repo))], repo)
        commit(repo, "new markdown without manifest")
        assert_failed(command(build, repo, env, ok=False), "new committed Markdown"); assert not bundle.parent.exists()
        print("PASS: new committed Markdown blocks packaging", flush=True)
        command(["git", "reset", "--hard", "HEAD~1"], repo)
        runtime = repo / "brain/state/today.md"
        runtime.write_text("as_of: 2026-09-28\nclaim_status: current\n")
        command(["git", "add", "-f", "brain/state/today.md"], repo)
        commit(repo, "accidental owner state")
        rejected = command(build, repo, env, ok=False)
        assert_failed(rejected, "committed owner runtime path")
        assert "committed owner runtime path rejected" in rejected.stderr; assert not bundle.parent.exists()
        print("PASS: committed owner runtime path blocks packaging", flush=True)
        command(["git", "reset", "--hard", "HEAD~1"], repo)
        private = repo / "brain/projects/acme.md"
        private.parent.mkdir(parents=True, exist_ok=True)
        private.write_text("Owner project notes\n")
        command(["git", "add", "-f", "brain/projects/acme.md"], repo)
        commit(repo, "accidental owner project")
        rejected = command(build, repo, env, ok=False)
        assert_failed(rejected, "committed owner project")
        assert "committed owner runtime path rejected: brain/projects/acme.md" in rejected.stderr
        assert not bundle.parent.exists()
        print("PASS: committed owner project blocks packaging", flush=True)
        command(["git", "reset", "--hard", "HEAD~1"], repo)
        bad = base / "bad-mirror" / "v1.0.0"
        bad.mkdir(parents=True)
        shutil.copy2(archive, bad / ASSET)
        with (bad / ASSET).open("ab") as fp:
            fp.write(b"corruption")
        bad_env = {**env, "SQLITE_MEM_RELEASE_BASE": (base / "bad-mirror").as_uri()}
        assert_failed(command(build, repo, bad_env, ok=False), "corrupt archive"); assert not bundle.parent.exists()
        (bad / ASSET).write_bytes(b"wrong release archive")
        assert_failed(command(build, repo, bad_env, ok=False), "wrong archive")
        assert not bundle.parent.exists()
        print("PASS: corrupt and wrong archives leave no output", flush=True)
        unsupported = command(build + ["--host", "windows-x86_64"], repo, env, ok=False)
        assert_failed(unsupported, "unsupported host")
        assert "unsupported" in unsupported.stderr.lower()
        assert not bundle.parent.exists()
        print("PASS: unsupported host refused", flush=True)
if __name__ == "__main__":
    try:
        test()
    except (AssertionError, RuntimeError, OSError, subprocess.CalledProcessError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)
