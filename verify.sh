#!/usr/bin/env bash
# verify.sh — re-run the known-good solvers to confirm the repo baseline.
# Run from the repo root: ./verify.sh
set -u

cd "$(dirname "$0")"
fail=0

run() {
    echo "==> $*"
    if "$@"; then
        echo "    OK"
    else
        echo "    FAIL"
        fail=1
    fi
}

# 1. Syntax-check every solver script
#
# Redirect bytecode out of the tree: a few challenge dirs contain root-owned
# __pycache__/ left behind by an earlier sudo run, which makes py_compile fail
# with EACCES even though the source is perfectly valid. PYTHONPYCACHEPREFIX
# sends all .pyc writes to a scratch dir, so the check tests syntax only.
PYCACHE_DIR="$(mktemp -d "${TMPDIR:-/tmp}/ctf-verify-pycache.XXXXXX")"
trap 'rm -rf "$PYCACHE_DIR"' EXIT
export PYTHONPYCACHEPREFIX="$PYCACHE_DIR"

echo "--- Syntax check (py_compile) ---"
while IFS= read -r f; do
    run python3 -m py_compile "$f"
done < <(find FirstRound FinalRound MetaCTF PicoCTF Test \
         \( -name 'solve*.py' -o -iname 'exploit*.py' \) -not -path '*/node_modules/*' 2>/dev/null)

# 2. Known working reruns (must print the flag / pass verification)
echo "--- Known-good solver reruns ---"
run python3 FirstRound/Crypto/AquaraPhotoBomb/solve.py
run python3 FirstRound/Crypto/CurveCollapse/solve.py
run python3 FirstRound/PWN/SenpaiNoticeMe/solve.py FirstRound/PWN/SenpaiNoticeMe/senpai
run python3 FirstRound/Forensice/Chall/ReverseEnginner/Deathnote/solve.py \
    FirstRound/Forensice/Chall/ReverseEnginner/Deathnote/death_note

echo
if [ "$fail" -eq 0 ]; then
    echo "ALL CHECKS PASSED"
else
    echo "SOME CHECKS FAILED"
    exit 1
fi
