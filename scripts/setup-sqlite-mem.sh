#!/usr/bin/env bash
set -euo pipefail

# setup-sqlite-mem.sh
# Acquires, verifies, and atomically installs the pinned v1.0.0 sqlite-mem binary.
# Fail-closed by design: an unpinned, tampered, or unverifiable archive is rejected
# before installation, and the prior bin/sqlite-mem and the owner database are
# preserved on every failure. Staging and functional probing happen inside the
# product folder only; no global TMPDIR is set.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
BIN_DIR="$ROOT_DIR/bin"
TARGET_BIN="$BIN_DIR/sqlite-mem"
STAGE_ROOT="$ROOT_DIR/scratch"

PINNED_VERSION="v1.0.0"
RELEASE_BASE="${SQLITE_MEM_RELEASE_BASE:-https://github.com/leebase/sqlite-mem/releases/download}"
SUMS_URL="$RELEASE_BASE/$PINNED_VERSION/SHA256SUMS.txt"

# --- Pinned archive digests (product source of truth) ----------------------
# Copied verbatim from the published v1.0.0 SHA256SUMS.txt at:
#   https://github.com/leebase/sqlite-mem/releases/download/v1.0.0/SHA256SUMS.txt
# NEVER populate these by hashing a downloaded archive. While blank the
# acquisition path fails closed. Fetch the sums file, paste the matching line,
# and re-run to enable verified acquisition.
pinned_sha256() {
  case "$1" in
    sqlite-mem-linux-x86_64-musl.zip)  printf '%s\n' '782fce3a86e1075e3ce0b5f9bde993a3f4fc8bb4442251899170916bbe3ce15f' ;;
    sqlite-mem-linux-aarch64-musl.zip) printf '%s\n' '5209475f9f3aebe870e3827038b01f8ee1d400480cc38429569803cae3cb5cf6' ;;
    sqlite-mem-macos-aarch64.zip)      printf '%s\n' 'b4f797db9fd2f4ea638013123f3ff08dd413bd3019fc72542a239027dd81a144' ;;
    sqlite-mem-macos-x86_64.zip)       printf '%s\n' 'ac8de0d6e3523ad30ed953e72066f448e2492ccfcd77a69b6f8dab4d2a7b4f37' ;;
    sqlite-mem-windows-x86_64.zip)     printf '%s\n' '39e00d00ffb51f00f3c8ecc69f60883af03fe4b3c6cae1279eafed4931251300' ;;
    *) printf '%s\n' '' ;;
  esac
}

FORCE=false
OVERRIDE_TARGET=""

usage() {
  cat <<'USAGE_EOF'
Usage: setup-sqlite-mem.sh [options] [target]

Downloads, verifies, and installs the pinned sqlite-mem release into bin/sqlite-mem.

Options:
  -f, --force               Re-download and overwrite an existing binary
  -p, --platform, --target  Target platform override
  -h, --help                Show this help message

Targets (one matching asset is selected; unknown targets are rejected):
  linux-x86_64-musl
  linux-aarch64-musl
  macos-aarch64
  macos-x86_64
  windows-x86_64        (native Git Bash only)
USAGE_EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -f|--force) FORCE=true; shift ;;
    -p|--platform|--target)
      [[ $# -ge 2 ]] || { echo "Error: $1 requires an argument" >&2; exit 1; }
      OVERRIDE_TARGET="$2"; shift 2 ;;
    --platform=*|--target=*) OVERRIDE_TARGET="${1#*=}"; shift ;;
    -h|--help) usage; exit 0 ;;
    -*) echo "Error: unknown option $1" >&2; usage >&2; exit 1 ;;
    *)
      if [[ -z "$OVERRIDE_TARGET" ]]; then OVERRIDE_TARGET="$1"; shift
      else echo "Error: multiple targets specified" >&2; exit 1; fi ;;
  esac
done

# Reject any release other than the pinned version (only v1.0.0 is pinned).
if [[ "${SQLITE_MEM_VERSION:-$PINNED_VERSION}" != "$PINNED_VERSION" ]]; then
  echo "Error: only the pinned release $PINNED_VERSION is supported (got '${SQLITE_MEM_VERSION}')." >&2
  echo "Nothing was changed. Retry: bash scripts/setup-sqlite-mem.sh" >&2
  exit 1
fi

normalize_target() {
  case "$1" in
    linux-x86_64-musl|linux-x86_64|linux-amd64|sqlite-mem-linux-x86_64-musl.zip) printf '%s\n' sqlite-mem-linux-x86_64-musl.zip ;;
    linux-aarch64-musl|linux-aarch64|linux-arm64|sqlite-mem-linux-aarch64-musl.zip) printf '%s\n' sqlite-mem-linux-aarch64-musl.zip ;;
    macos-aarch64|macos-arm64|darwin-arm64|darwin-aarch64|sqlite-mem-macos-aarch64.zip) printf '%s\n' sqlite-mem-macos-aarch64.zip ;;
    macos-x86_64|darwin-x86_64|sqlite-mem-macos-x86_64.zip) printf '%s\n' sqlite-mem-macos-x86_64.zip ;;
    windows-x86_64|windows-amd64|sqlite-mem-windows-x86_64.zip) printf '%s\n' sqlite-mem-windows-x86_64.zip ;;
    *) echo "Error: unknown target '$1'." >&2; return 1 ;;
  esac
}

detect_host_asset() {
  case "$(uname -s)" in
    Linux) case "$(uname -m)" in
             x86_64|amd64)   printf '%s\n' sqlite-mem-linux-x86_64-musl.zip ;;
             aarch64|arm64)  printf '%s\n' sqlite-mem-linux-aarch64-musl.zip ;;
             *) echo "Error: unsupported Linux architecture: $(uname -m)" >&2; return 1 ;;
           esac ;;
    Darwin) case "$(uname -m)" in
              arm64|aarch64) printf '%s\n' sqlite-mem-macos-aarch64.zip ;;
              x86_64)        printf '%s\n' sqlite-mem-macos-x86_64.zip ;;
              *) echo "Error: unsupported macOS architecture: $(uname -m)" >&2; return 1 ;;
            esac ;;
    MINGW64_NT-*|MINGW32_NT-*) case "$(uname -m)" in
              x86_64|amd64) printf '%s\n' sqlite-mem-windows-x86_64.zip ;;
              *) echo "Error: unsupported Windows architecture: $(uname -m)" >&2; return 1 ;;
            esac ;;
    *) echo "Error: unsupported operating system: $(uname -s)" >&2; return 1 ;;
  esac
}

if [[ -n "$OVERRIDE_TARGET" ]]; then
  if ! ASSET_NAME="$(normalize_target "$OVERRIDE_TARGET")"; then
    echo "Nothing was changed." >&2; exit 1
  fi
else
  if ! ASSET_NAME="$(detect_host_asset)"; then exit 1; fi
fi

# A Windows override cannot turn a non-Windows run into native verification.
if [[ "$ASSET_NAME" == sqlite-mem-windows-* ]]; then
  if [[ "$(detect_host_asset)" != sqlite-mem-windows-x86_64.zip ]]; then
    echo "Error: Windows requires native x86_64 Git Bash. Nothing was changed." >&2
    exit 1
  fi
  TARGET_BIN="$BIN_DIR/sqlite-mem.exe"
fi

# In-folder staging. Never set TMPDIR; never use OS-selected temp storage.
mkdir -p "$STAGE_ROOT"
STAGE_DIR="$(mktemp -d "$STAGE_ROOT/sqlite-mem-setup.XXXXXX")"
cleanup() { rm -rf "$STAGE_DIR"; }
trap cleanup EXIT

sha256_of() {
  if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | awk '{print $1}'
  elif command -v shasum >/dev/null 2>&1; then shasum -a 256 "$1" | awk '{print $1}'
  else echo "Error: sha256sum or shasum is required." >&2; return 1; fi
}

# A version string alone is never sufficient: the binary must pass health and a
# real semantic save/ask round-trip against a disposable in-folder database.
# The ask phase must yield real retrieved results: output must parse as JSON
# and contain at least one result with nonempty content and a nonempty source
# path. Echoing the raw query text alone never satisfies the probe.
probe_binary() {
  local bin="$1" db="$2" v out
  [[ -x "$bin" ]] || return 1
  v="$("$bin" --version 2>/dev/null || true)"
  [[ "$v" == *1.0.0* ]] || return 1
  "$bin" info --db "$db" --verify >/dev/null 2>&1 || return 1
  "$bin" save --db "$db" \
    --content "Folder Chief keeps authoritative knowledge in Markdown and uses sqlite-mem as a derived local index." \
    --meta kind=review --meta status=current \
    --source "chief/manual/capabilities/sqlite-mem.md" >/dev/null 2>&1 || return 1
  out="$("$bin" ask --db "$db" --mode semantic --query "Where does the owner keep authoritative knowledge?" 2>/dev/null)" || return 1
  # Parse only retrieved results, never the echoed query or other JSON fields.
  # Python is also required by the shipped index verifier. Missing or malformed
  # JSON support fails the functional probe before the binary is installed.
  printf '%s' "$out" | "$PYTHON" -c '
import json, sys
try:
    data = json.load(sys.stdin)
    results = data.get("results", [])
    if not isinstance(results, list): raise ValueError("results is not a list")
    for row in results:
        if not isinstance(row, dict): continue
        content = row.get("content")
        meta = row.get("metadata") or {}
        system = row.get("system") or {}
        source = row.get("source") or (meta.get("path") if isinstance(meta, dict) else None) or (system.get("source") if isinstance(system, dict) else None)
        if (isinstance(content, str) and content.strip() and
            isinstance(source, str) and source.split("#", 1)[0] == "chief/manual/capabilities/sqlite-mem.md" and
            "derived local index" in content.lower()):
            sys.exit(0)
except (ValueError, TypeError, AttributeError):
    pass
sys.exit(1)
'
}

# JSON parsing is required for a trustworthy semantic result; fail before any
# download or binary replacement when it is unavailable.
PYTHON=""
for python_candidate in python3 python; do
  if command -v "$python_candidate" >/dev/null 2>&1 &&
     "$python_candidate" -c 'import json, sys, zipfile; assert sys.version_info.major == 3; assert json.loads("{\"ok\": true}")["ok"]' >/dev/null 2>&1; then
    PYTHON="$python_candidate"
    break
  fi
done
if [[ -z "$PYTHON" ]]; then
  echo "Error: a working Python 3 (python3 or python) with JSON support is required. Nothing was changed." >&2
  exit 1
fi
if [[ "$ASSET_NAME" == sqlite-mem-windows-* ]] &&
   ! "$PYTHON" -c 'import os; assert os.name == "nt"' >/dev/null 2>&1; then
  echo "Error: Windows verification requires native Windows Python. Nothing was changed." >&2
  exit 1
fi

# Reject a corrupt existing binary even if its --version output looks plausible.
if [[ "$FORCE" != true && -f "$TARGET_BIN" ]]; then
  chmod +x "$TARGET_BIN" 2>/dev/null || true
  if probe_binary "$TARGET_BIN" "$STAGE_DIR/existing.db"; then
    echo "sqlite-mem is already installed and functionally verified at $TARGET_BIN."
    echo "Use --force to reinstall."
    exit 0
  fi
  echo "Error: existing $TARGET_BIN failed functional verification (possible corruption)." >&2
  echo "Nothing was changed. Retry: bash scripts/setup-sqlite-mem.sh --force" >&2
  exit 1
fi

DOWNLOAD_URL="$RELEASE_BASE/$PINNED_VERSION/$ASSET_NAME"
EXPECTED_SHA="$(pinned_sha256 "$ASSET_NAME")"

if [[ -z "$EXPECTED_SHA" ]]; then
  echo "Error: no published SHA-256 is pinned for $ASSET_NAME ($PINNED_VERSION)." >&2
  echo "Blocker: the published checksum source has not been fetched and pinned: $SUMS_URL" >&2
  echo "Refusing to accept an archive without a pinned, published digest. Nothing was changed." >&2
  echo "To pin: fetch $SUMS_URL, copy the $ASSET_NAME line into scripts/setup-sqlite-mem.sh, then re-run." >&2
  exit 1
fi

ARCHIVE_PATH="$STAGE_DIR/$ASSET_NAME"
echo "Downloading $ASSET_NAME ..."
if ! curl -fsSL --max-time 180 "$DOWNLOAD_URL" -o "$ARCHIVE_PATH"; then
  echo "Error: failed to download $DOWNLOAD_URL" >&2
  echo "Nothing was changed. Retry when the network/credentials are available: bash scripts/setup-sqlite-mem.sh" >&2
  exit 1
fi

ACTUAL_SHA="$(sha256_of "$ARCHIVE_PATH")"
if [[ "$ACTUAL_SHA" != "$EXPECTED_SHA" ]]; then
  echo "Error: checksum mismatch for $ASSET_NAME." >&2
  echo "  expected (pinned): $EXPECTED_SHA" >&2
  echo "  actual (download): $ACTUAL_SHA" >&2
  echo "Refusing to extract a tampered or corrupt archive. Nothing was changed." >&2
  exit 1
fi

EXTRACT_DIR="$STAGE_DIR/extracted"
mkdir -p "$EXTRACT_DIR"
if command -v unzip >/dev/null 2>&1; then
  unzip -q -o "$ARCHIVE_PATH" -d "$EXTRACT_DIR"
else
  "$PYTHON" -m zipfile -e "$ARCHIVE_PATH" "$EXTRACT_DIR"
fi

CANDIDATE=""
for cand in "$EXTRACT_DIR/sqlite-mem" "$EXTRACT_DIR"/*/sqlite-mem \
            "$EXTRACT_DIR/sqlite-mem.exe" "$EXTRACT_DIR"/*/sqlite-mem.exe; do
  if [[ -f "$cand" ]]; then CANDIDATE="$cand"; break; fi
done
if [[ -z "$CANDIDATE" ]]; then
  echo "Error: sqlite-mem binary not found in $ASSET_NAME. Nothing was changed." >&2
  exit 1
fi
chmod +x "$CANDIDATE"

# Functional verification happens on the staged candidate BEFORE atomic install.
if ! probe_binary "$CANDIDATE" "$STAGE_DIR/probe.db"; then
  echo "Error: staged $ASSET_NAME failed functional verification (info --verify / save / semantic ask)." >&2
  echo "Refusing to install. Nothing was changed; prior bin/sqlite-mem (if any) is intact." >&2
  exit 1
fi

mkdir -p "$BIN_DIR"
if [[ -f "$TARGET_BIN" ]]; then cp -p "$TARGET_BIN" "$STAGE_DIR/prior-sqlite-mem.bak"; fi
mv -f "$CANDIDATE" "$TARGET_BIN"
chmod +x "$TARGET_BIN"

echo "Installed verified sqlite-mem $PINNED_VERSION at $TARGET_BIN"
