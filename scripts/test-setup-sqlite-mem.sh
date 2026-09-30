#!/usr/bin/env bash
# scripts/test-setup-sqlite-mem.sh
# Bounded oracle for scripts/setup-sqlite-mem.sh. Runs entirely inside the repo
# (disposable scratch under ./scratch, removed on exit). No global TMPDIR is set.
# Fixtures prove: single-asset selection, unknown/alternate-version/Windows
# rejection, pre-extraction checksum rejection, corrupt-but-plausible binary
# rejection, prior bin/DB preservation, in-folder staging, and a real semantic
# save/ask probe. The real matched download runs only against the PUBLISHED
# v1.0.0 SHA256SUMS.txt; if that source is unreachable or blocked by host DNS,
# the acquisition oracle is reported BLOCKED (never PASS) and this script exits 3.

set -uo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"
SETUP="$REPO_ROOT/scripts/setup-sqlite-mem.sh"
SUMS_URL="https://github.com/leebase/sqlite-mem/releases/download/v1.0.0/SHA256SUMS.txt"
RELEASE_BASE="${SQLITE_MEM_RELEASE_BASE:-https://github.com/leebase/sqlite-mem/releases/download}"

PASS=0; FAIL=0; BLOCKED=0
ok(){ echo "PASS: $*"; PASS=$((PASS+1)); }
bad(){ echo "FAIL: $*"; FAIL=$((FAIL+1)); }
blk(){ echo "BLOCKED: $*"; BLOCKED=$((BLOCKED+1)); }

mkdir -p "$REPO_ROOT/scratch"
SANDBOX="$(mktemp -d "$REPO_ROOT/scratch/test-setup-sqlite-mem.XXXXXX")"
cleanup_all(){ rm -rf "$SANDBOX"; rmdir "$REPO_ROOT/scratch" 2>/dev/null || true; }
trap cleanup_all EXIT

bash -n "$SETUP" && ok "setup-sqlite-mem.sh parses" || bad "setup-sqlite-mem.sh syntax error"

# --- static: in-folder staging, no global temp, real semantic probe --------
grep -q 'mktemp -d -t' "$SETUP" && bad "uses mktemp -d -t (OS-selected temp)" || ok "no OS-selected mktemp template"
grep -qE 'export[[:space:]]+TMPDIR|(^|[^A-Za-z_])TMPDIR=' "$SETUP" && bad "sets TMPDIR" || ok "does not set TMPDIR"
grep -q 'scratch' "$SETUP" && ok "stages inside the product folder" || bad "no in-folder staging"
grep -q -- '--mode semantic' "$SETUP" && ok "performs a semantic ask probe" || bad "no semantic ask probe"
grep -q 'info --db' "$SETUP" && ok "runs info --verify probe" || bad "no info --verify probe"
grep -q 'purge\|--purge' "$SETUP" && bad "setup references destructive purge" || ok "no destructive purge in setup"
grep -q 'SETUP_SQLITE_MEM_TEST_MODE' "$SETUP" && bad "still contains SETUP_SQLITE_MEM_TEST_MODE" || ok "no test mode override in setup"

# Verify all 5 published digests are pinned in setup-sqlite-mem.sh
grep -q '5209475f9f3aebe870e3827038b01f8ee1d400480cc38429569803cae3cb5cf6' "$SETUP" && ok "pinned linux-aarch64 digest present" || bad "missing linux-aarch64 digest"
grep -q '782fce3a86e1075e3ce0b5f9bde993a3f4fc8bb4442251899170916bbe3ce15f' "$SETUP" && ok "pinned linux-x86_64 digest present" || bad "missing linux-x86_64 digest"
grep -q 'b4f797db9fd2f4ea638013123f3ff08dd413bd3019fc72542a239027dd81a144' "$SETUP" && ok "pinned macos-aarch64 digest present" || bad "missing macos-aarch64 digest"
grep -q 'ac8de0d6e3523ad30ed953e72066f448e2492ccfcd77a69b6f8dab4d2a7b4f37' "$SETUP" && ok "pinned macos-x86_64 digest present" || bad "missing macos-x86_64 digest"
grep -q '39e00d00ffb51f00f3c8ecc69f60883af03fe4b3c6cae1279eafed4931251300' "$SETUP" && ok "pinned windows-x86_64 digest present" || bad "missing windows-x86_64 digest"

make_sandbox() { # $1 name -> echoes sandbox repo path
  local d="$SANDBOX/$1"; mkdir -p "$d/scripts" "$d/bin" "$d/brain" "$d/chief/manual/capabilities"
  cp "$SETUP" "$d/scripts/setup-sqlite-mem.sh"
  printf '# sqlite-mem\n' > "$d/chief/manual/capabilities/sqlite-mem.md"
  printf 'PRIOR-BIN\n' > "$d/bin/sqlite-mem"; chmod +x "$d/bin/sqlite-mem"
  printf 'OWNER-DB\n' > "$d/brain/.sqlite-mem.db"
  printf '%s\n' "$d"
}
prior_intact() { # $1 sandbox
  [[ "$(cat "$1/bin/sqlite-mem" 2>/dev/null)" == "PRIOR-BIN" && \
     "$(cat "$1/brain/.sqlite-mem.db" 2>/dev/null)" == "OWNER-DB" ]]
}
sha256_of() {
  if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | awk '{print $1}'
  else shasum -a 256 "$1" | awk '{print $1}'; fi
}
make_zip() { # $1 dir with file 'sqlite-mem', $2 out.zip
  if command -v zip >/dev/null 2>&1; then ( cd "$1" && zip -q -X "$2" sqlite-mem )
  elif command -v python3 >/dev/null 2>&1; then
    python3 -c 'import sys,zipfile,os;z=zipfile.ZipFile(sys.argv[2],"w");z.write(os.path.join(sys.argv[1],"sqlite-mem"),"sqlite-mem");z.close()' "$1" "$2"
  else return 1; fi
}
host_asset() {
  case "$(uname -s)/$(uname -m)" in
    Linux/x86_64|Linux/amd64) echo sqlite-mem-linux-x86_64-musl.zip ;;
    Linux/aarch64|Linux/arm64) echo sqlite-mem-linux-aarch64-musl.zip ;;
    Darwin/arm64|Darwin/aarch64) echo sqlite-mem-macos-aarch64.zip ;;
    Darwin/x86_64) echo sqlite-mem-macos-x86_64.zip ;;
    *) echo "" ;;
  esac
}
pinned_digest() {
  case "$1" in
    sqlite-mem-linux-x86_64-musl.zip)  echo '782fce3a86e1075e3ce0b5f9bde993a3f4fc8bb4442251899170916bbe3ce15f' ;;
    sqlite-mem-linux-aarch64-musl.zip) echo '5209475f9f3aebe870e3827038b01f8ee1d400480cc38429569803cae3cb5cf6' ;;
    sqlite-mem-macos-aarch64.zip)      echo 'b4f797db9fd2f4ea638013123f3ff08dd413bd3019fc72542a239027dd81a144' ;;
    sqlite-mem-macos-x86_64.zip)       echo 'ac8de0d6e3523ad30ed953e72066f448e2492ccfcd77a69b6f8dab4d2a7b4f37' ;;
    sqlite-mem-windows-x86_64.zip)     echo '39e00d00ffb51f00f3c8ecc69f60883af03fe4b3c6cae1279eafed4931251300' ;;
    *) echo "" ;;
  esac
}

ASSET="$(host_asset)"
HAVE_BIN=0; [[ -x "$REPO_ROOT/bin/sqlite-mem" ]] && HAVE_BIN=1
CAN_ZIP=0; { command -v zip >/dev/null 2>&1 || command -v python3 >/dev/null 2>&1; } && CAN_ZIP=1

# --- rejection fixtures ----------------------------------------------------
d="$(make_sandbox unknown)"; if bash "$d/scripts/setup-sqlite-mem.sh" --platform plan9-z80 >/dev/null 2>&1
  then bad "unknown target accepted"; else ok "unknown target rejected"; fi
prior_intact "$d" && ok "unknown target preserved prior bin+DB" || bad "unknown target mutated state"

d="$(make_sandbox altver)"; if SQLITE_MEM_VERSION=v0.9.0 bash "$d/scripts/setup-sqlite-mem.sh" --force >/dev/null 2>&1
  then bad "alternate version accepted"; else ok "alternate version rejected"; fi
prior_intact "$d" && ok "alternate version preserved prior bin+DB" || bad "alternate version mutated state"

d="$(make_sandbox windows)"; out="$(bash "$d/scripts/setup-sqlite-mem.sh" --platform windows-x86_64 2>&1)"
  if [[ $? -ne 0 ]] && grep -qi 'unverified' <<<"$out"; then ok "windows refused as unverified"
  else bad "windows not refused with unverified reason"; fi

d="$(make_sandbox pinmissing)"
sed -i -E 's/[0-9a-f]{64}//g' "$d/scripts/setup-sqlite-mem.sh"
out="$(bash "$d/scripts/setup-sqlite-mem.sh" --force 2>&1)"
if [[ $? -ne 0 ]] && grep -qi 'checksum source\|SHA-256 is pinned\|Blocker' <<<"$out"; then ok "unpinned digest fails closed"
else bad "unpinned digest did not fail closed"; fi
prior_intact "$d" && ok "unpinned path preserved prior bin+DB" || bad "unpinned path mutated state"

# --- download failure with scoped curl shim --------------------------------
d="$(make_sandbox dlfail)"
mkdir -p "$d/shim"
cat > "$d/shim/curl" <<'EOF'
#!/usr/bin/env bash
echo "curl: (6) Could not resolve host: github.com" >&2
exit 6
EOF
chmod +x "$d/shim/curl"
if PATH="$d/shim:$PATH" bash "$d/scripts/setup-sqlite-mem.sh" --force >"$d/log" 2>&1; then
  bad "download failure accepted"
else
  ok "download failure handled cleanly"
fi
prior_intact "$d" && ok "download failure preserved prior bin+DB" || bad "download failure mutated state"

# --- tamper fixture with scoped curl shim ----------------------------------
d="$(make_sandbox tamper)"
mkdir -p "$d/shim"
cat > "$d/shim/curl" <<'EOF'
#!/usr/bin/env bash
out=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    -o) out="$2"; shift 2 ;;
    *) shift ;;
  esac
done
if [[ -n "$out" ]]; then
  printf 'CORRUPT-TAMPERED-BYTES-DO-NOT-MATCH-PINNED-SHA256\n' > "$out"
fi
exit 0
EOF
chmod +x "$d/shim/curl"
if PATH="$d/shim:$PATH" bash "$d/scripts/setup-sqlite-mem.sh" --force >"$d/log" 2>&1; then
  bad "tampered archive accepted"
else
  ok "tampered archive rejected before install"
fi
prior_intact "$d" && ok "tamper preserved prior bin+DB" || bad "tamper mutated state"

# --- staged asset and candidate probe fixtures (scoped curl shim) ----------
if [[ "$HAVE_BIN" == 1 && "$CAN_ZIP" == 1 && -n "$ASSET" ]]; then
  d="$(make_sandbox good)"; mkdir -p "$d/pkg" "$d/shim"
  cp "$REPO_ROOT/bin/sqlite-mem" "$d/pkg/sqlite-mem"
  make_zip "$d/pkg" "$d/$ASSET"; sum="$(sha256_of "$d/$ASSET")"
  pindg="$(pinned_digest "$ASSET")"
  sed -i "s/$pindg/$sum/" "$d/scripts/setup-sqlite-mem.sh"
  cat > "$d/shim/curl" <<EOF
#!/usr/bin/env bash
out=""
while [[ \$# -gt 0 ]]; do
  case "\$1" in
    -o) out="\$2"; shift 2 ;;
    *) shift ;;
  esac
done
if [[ -n "\$out" ]]; then
  cp "$d/$ASSET" "\$out"
fi
exit 0
EOF
  chmod +x "$d/shim/curl"
  if PATH="$d/shim:$PATH" bash "$d/scripts/setup-sqlite-mem.sh" --force >"$d/log" 2>&1; then
    ok "matched asset staged+installed"
  else
    bad "matched asset acquisition failed: $(tail -2 "$d/log")"
  fi
  [[ -x "$d/bin/sqlite-mem" ]] && ok "verified binary installed executable" || bad "binary not installed"
  [[ "$(cat "$d/brain/.sqlite-mem.db")" == "OWNER-DB" ]] && ok "owner DB preserved on success" || bad "owner DB mutated on success"
  "$d/bin/sqlite-mem" info --db "$d/p.db" --verify >/dev/null 2>&1 && ok "installed info --verify passes" || bad "installed info --verify fails"
  if ls "$d/scratch"/sqlite-mem-setup.* >/dev/null 2>&1; then bad "staging dir left behind"; else ok "in-folder staging cleaned up"; fi
else
  blk "matched asset staging fixture skipped (no in-repo bin/sqlite-mem, no zip tool, or unsupported host)"
fi

# Corrupt binary candidate that prints a plausible version but fails real probes.
if [[ "$CAN_ZIP" == 1 && -n "$ASSET" ]]; then
  d="$(make_sandbox corrupt)"; mkdir -p "$d/pkg" "$d/shim"
  cat > "$d/pkg/sqlite-mem" <<'EOF'
#!/usr/bin/env bash
[[ "${1:-}" == "--version" ]] && { echo "sqlite-mem 1.0.0"; exit 0; }
exit 1
EOF
  chmod +x "$d/pkg/sqlite-mem"
  make_zip "$d/pkg" "$d/$ASSET"
  sum="$(sha256_of "$d/$ASSET")"
  pindg="$(pinned_digest "$ASSET")"
  sed -i "s/$pindg/$sum/" "$d/scripts/setup-sqlite-mem.sh"
  cat > "$d/shim/curl" <<EOF
#!/usr/bin/env bash
out=""
while [[ \$# -gt 0 ]]; do
  case "\$1" in
    -o) out="\$2"; shift 2 ;;
    *) shift ;;
  esac
done
if [[ -n "\$out" ]]; then
  cp "$d/$ASSET" "\$out"
fi
exit 0
EOF
  chmod +x "$d/shim/curl"
  if PATH="$d/shim:$PATH" bash "$d/scripts/setup-sqlite-mem.sh" --force >"$d/log" 2>&1; then
    bad "plausible-version corrupt binary accepted"
  else
    ok "plausible-version corrupt binary rejected"
  fi
  prior_intact "$d" && ok "corrupt candidate preserved prior bin+DB" || bad "corrupt candidate mutated state"
else
  blk "corrupt-binary candidate fixture skipped (no zip tool)"
fi

# Valid health/save but empty semantic results must fail before install.
if [[ "$CAN_ZIP" == 1 && -n "$ASSET" ]]; then
  d="$(make_sandbox emptyresults)"; mkdir -p "$d/pkg" "$d/shim"
  cat > "$d/pkg/sqlite-mem" <<'EOF'
#!/usr/bin/env bash
case "${1:-}" in
  --version) echo 'sqlite-mem 1.0.0'; exit 0 ;;
  info|save) exit 0 ;;
  ask) printf '%s\n' '{"query":"Where does the owner keep authoritative knowledge?","results":[]}'; exit 0 ;;
esac
exit 1
EOF
  chmod +x "$d/pkg/sqlite-mem"
  make_zip "$d/pkg" "$d/$ASSET"
  sum="$(sha256_of "$d/$ASSET")"; pindg="$(pinned_digest "$ASSET")"
  sed -i "s/$pindg/$sum/" "$d/scripts/setup-sqlite-mem.sh"
  cat > "$d/shim/curl" <<EOF
#!/usr/bin/env bash
out=""
while [[ \$# -gt 0 ]]; do
  case "\$1" in
    -o) out="\$2"; shift 2 ;;
    *) shift ;;
  esac
done
[[ -n "\$out" ]] && cp "$d/$ASSET" "\$out"
exit 0
EOF
  chmod +x "$d/shim/curl"
  if PATH="$d/shim:$PATH" bash "$d/scripts/setup-sqlite-mem.sh" --force >"$d/log" 2>&1; then
    bad "empty semantic results accepted"
  else
    ok "empty semantic results rejected"
  fi
  prior_intact "$d" && ok "empty results preserved prior binary and owner DB" || bad "empty results mutated prior binary or owner DB"
else
  blk "empty-results fixture skipped (no zip tool or unsupported host)"
fi

# Echoed query placed in a result row with a source must also fail.
if [[ "$CAN_ZIP" == 1 && -n "$ASSET" ]]; then
  d="$(make_sandbox echoresults)"; mkdir -p "$d/pkg" "$d/shim"
  cat > "$d/pkg/sqlite-mem" <<'EOF'
#!/usr/bin/env bash
case "${1:-}" in
  --version) echo 'sqlite-mem 1.0.0'; exit 0 ;;
  info|save) exit 0 ;;
  ask) printf '%s\n' '{"query":"Where does the owner keep authoritative knowledge?","results":[{"content":"Where does the owner keep authoritative knowledge?","source":"x"}]}'; exit 0 ;;
esac
exit 1
EOF
  chmod +x "$d/pkg/sqlite-mem"
  make_zip "$d/pkg" "$d/$ASSET"
  sum="$(sha256_of "$d/$ASSET")"; pindg="$(pinned_digest "$ASSET")"
  sed -i "s/$pindg/$sum/" "$d/scripts/setup-sqlite-mem.sh"
  cat > "$d/shim/curl" <<EOF
#!/usr/bin/env bash
out=""
while [[ \$# -gt 0 ]]; do
  case "\$1" in
    -o) out="\$2"; shift 2 ;;
    *) shift ;;
  esac
done
[[ -n "\$out" ]] && cp "$d/$ASSET" "\$out"
exit 0
EOF
  chmod +x "$d/shim/curl"
  if PATH="$d/shim:$PATH" bash "$d/scripts/setup-sqlite-mem.sh" --force >"$d/log" 2>&1; then
    bad "echoed-query semantic result accepted"
  else
    ok "echoed-query semantic result rejected"
  fi
  prior_intact "$d" && ok "echoed query preserved prior binary and owner DB" || bad "echoed query mutated prior binary or owner DB"
else
  blk "empty-results fixture skipped (no zip tool or unsupported host)"
fi

# Existing corrupt binary with plausible version, no --force -> reject, preserve.
d="$(make_sandbox existingcorrupt)"
cat > "$d/bin/sqlite-mem" <<'EOF'
#!/usr/bin/env bash
[[ "${1:-}" == "--version" ]] && { echo "sqlite-mem 1.0.0"; exit 0; }
exit 1
EOF
chmod +x "$d/bin/sqlite-mem"
if bash "$d/scripts/setup-sqlite-mem.sh" >/dev/null 2>&1; then bad "existing corrupt binary accepted without --force"
else ok "existing corrupt binary rejected without --force"; fi
[[ "$(cat "$d/bin/sqlite-mem")" == *1.0.0* ]] && ok "existing corrupt binary left in place (preserved)" || bad "existing corrupt binary altered"

# Existing healthy binary, no --force -> recognized and verified, not replaced.
if [[ "$HAVE_BIN" == 1 ]]; then
  d="$(make_sandbox existinggood)"; cp "$REPO_ROOT/bin/sqlite-mem" "$d/bin/sqlite-mem"; chmod +x "$d/bin/sqlite-mem"
  before="$(sha256_of "$d/bin/sqlite-mem")"
  if bash "$d/scripts/setup-sqlite-mem.sh" >"$d/log" 2>&1; then ok "existing verified binary recognized"
  else bad "existing verified binary not recognized: $(tail -1 "$d/log")"; fi
  after="$(sha256_of "$d/bin/sqlite-mem")"
  [[ "$before" == "$after" ]] && ok "existing verified binary left untouched" || bad "existing verified binary replaced"
fi

# --- real matched download against the PUBLISHED checksum source -----------
if [[ -n "$ASSET" ]]; then
  sums="$SANDBOX/SHA256SUMS.txt"
  if curl -fsSL --max-time 40 "$SUMS_URL" -o "$sums" 2>"$SANDBOX/curl.err"; then
    dg="$(awk -v a="$ASSET" '$2==a||$2=="*"a{print $1;exit}' "$sums")"
    pindg="$(pinned_digest "$ASSET")"
    if [[ -z "$dg" ]]; then
      blk "published SHA256SUMS.txt has no entry for $ASSET"
    elif [[ "$dg" != "$pindg" ]]; then
      bad "published SHA256SUMS.txt digest ($dg) does not match pinned digest ($pindg) for $ASSET"
    else
      ok "published SHA256SUMS.txt matches pinned digest for $ASSET ($dg)"
      d="$(make_sandbox real)"
      if bash "$d/scripts/setup-sqlite-mem.sh" --force >"$d/log" 2>&1; then
        ok "real matched download verified against published SHA256SUMS.txt and installed ($ASSET)"
        "$d/bin/sqlite-mem" info --db "$d/real.db" --verify >/dev/null 2>&1 && ok "real installed info --verify passes"
      else
        if grep -qiE 'resolve host|timed out|connection refused|failed to download' "$d/log"; then
          blk "host network/DNS blocked during archive download: $(tail -2 "$d/log")"
        else
          bad "real matched download failed: $(tail -2 "$d/log")"
        fi
      fi
    fi
  else
    blk "host network/DNS: published SHA256SUMS.txt unreachable: $(tail -1 "$SANDBOX/curl.err" 2>/dev/null) [$SUMS_URL]"
  fi
else
  blk "real matched download skipped (unsupported host for the five published assets)"
fi

echo
echo "Summary: PASS=$PASS FAIL=$FAIL BLOCKED=$BLOCKED"
if [[ "$FAIL" -gt 0 ]]; then echo "RESULT: FAIL"; exit 1; fi
if [[ "$BLOCKED" -gt 0 ]]; then echo "RESULT: BLOCKED (safe staging/probe paths verified; acquisition oracle NOT proven)"; exit 3; fi
echo "RESULT: PASS"; exit 0
