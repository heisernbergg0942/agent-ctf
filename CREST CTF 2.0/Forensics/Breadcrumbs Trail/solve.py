#!/usr/bin/env python3
"""Breadcrumbs Trail — recover the flag from the matching recovery manifest.

Evidence chain:
  deploy (uid 1002) sudo -> root (uid 0) rotate-worker --recover
  root -> worker (uid 1003) local recovery session over loopback
  restore archive_id=9c7d4e21 checkpoint=7f31c2a9 -> commits worker history
  recovery manifest id/checkpoint match -> base64 fragment -> flag
"""
import base64
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name: str) -> str:
    return (HERE / name).read_text(errors="replace")


def main() -> int:
    manifest = read("var_lib_app_worker_recovery_manifest.conf")
    history = read("var_lib_app_worker_history_20260918021406.state")
    stage = read("var_tmp_stage_state.txt")
    syslog = read("var_log_syslog.log")

    ident = re.search(r"^id=(\S+)$", manifest, re.M).group(1)
    checkpoint = re.search(r"^checkpoint=(\S+)$", manifest, re.M).group(1)

    # Correlate the manifest with the state artifacts and the restore event.
    assert re.search(rf"^archive_id={ident}$", history, re.M), "history archive mismatch"
    assert re.search(rf"^checkpoint={checkpoint}$", history, re.M), "history checkpoint mismatch"
    assert re.search(rf"^archive_id={ident}$", stage, re.M), "stage archive mismatch"
    assert (
        f"checkpoint={checkpoint} archive_id={ident}" in syslog
    ), "no restore event for this archive/checkpoint"

    encoding = re.search(r"^encoding=(\S+)$", manifest, re.M).group(1)
    fragment = re.search(r"^fragment=(\S+)$", manifest, re.M).group(1)
    if encoding == "base64":
        flag = base64.b64decode(fragment).decode()
    else:
        flag = fragment

    print(f"[*] archive_id={ident} checkpoint={checkpoint} (history/stage/syslog agree)")
    print(f"[*] encoding={encoding}")
    print(f"[+] FLAG: {flag}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
