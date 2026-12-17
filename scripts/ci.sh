#!/bin/sh
# Portable, offline verification for this repository - the same checks the
# GitHub Actions "Verify" workflow runs on every commit.
#
# No local hooks, Desktop files, passphrase, network or machine state are
# needed. Works from any clone or copy of the repository:
#
#     ./scripts/ci.sh
#
# Every build goes to a temporary directory, so the working tree is left
# untouched. Exits non-zero on the first failure.
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT"
PY=${PYTHON:-python3}
case "$PY" in
  /*) ;;
  *) PY=$(command -v "$PY") || { printf 'ci: python3 not found\n' >&2; exit 1; } ;;
esac
PYDIR=$(dirname -- "$PY")

export TZ=America/New_York
export LC_ALL=C.UTF-8
export PYTHONHASHSEED=0
export PYTHONDONTWRITEBYTECODE=1

say() { printf '\n== %s ==\n' "$1"; }

# Source snapshot so we can prove verification never edits tracked inputs.
snapshot() {
  if git -C "$ROOT" rev-parse --git-dir >/dev/null 2>&1; then
    git -C "$ROOT" status --porcelain 2>/dev/null || true
  fi
}
BEFORE=$(snapshot)

say "Compile check"
# compile() parses without writing .pyc files (py_compile ignores
# PYTHONDONTWRITEBYTECODE), keeping the working tree untouched.
"$PY" - <<'PY'
from pathlib import Path
paths = sorted(Path("scripts").glob("*.py")) + [Path("edit.py")]
for p in paths:
    compile(p.read_text(encoding="utf-8"), str(p), "exec")
print(f"compiled {len(paths)} Python file(s)")
PY

say "Required source data"
test -f "data/site.json"
test -s "data/site.json"
test -f "data/pages/index.md" || test -f "data/pages/index.html"
test -f "data/words.txt"
test -s "data/words.txt"

say "Unit tests"
"$PY" -m unittest discover -s tests -v

CLEAN_HOME=$(mktemp -d "${TMPDIR:-/tmp}/flamingo-ci-home.XXXXXX")
CLEAN_OUT=$(mktemp -d "${TMPDIR:-/tmp}/flamingo-ci-out.XXXXXX")
trap 'rm -rf "$CLEAN_HOME" "$CLEAN_OUT"' EXIT INT TERM

# env -i drops the user's HOME, credentials, proxies and other machine state.
# PATH keeps only the Python interpreter's directory and stock system paths,
# so no personal helper scripts can satisfy a build step.
clean_python() {
  env -i \
    PATH="$PYDIR:/usr/local/bin:/usr/bin:/bin" \
    HOME="$CLEAN_HOME" \
    TMPDIR="${TMPDIR:-/tmp}" \
    TZ="$TZ" \
    PYTHONHASHSEED="$PYTHONHASHSEED" \
    PYTHONDONTWRITEBYTECODE="$PYTHONDONTWRITEBYTECODE" \
    "$PY" "$@"
}

say "Clean-environment build (empty HOME, no local files or network)"
clean_python scripts/build.py --out "$CLEAN_OUT" --no-write-back --no-auto-translate
test -f "$CLEAN_OUT/index.html"

say "Sanitizer and content check"
clean_python scripts/build.py --check

say "Committed site matches a fresh offline build"
clean_python scripts/check_site.py

say "Ledger privacy check (no key or Desktop file needed)"
"$PY" scripts/build_flank.py --check-privacy

AFTER=$(snapshot)
if [ "$BEFORE" != "$AFTER" ]; then
  printf 'FAIL  verification modified tracked files:\n' >&2
  printf '%s\n' "$AFTER" >&2
  exit 1
fi

say "All portable checks passed"
