#!/usr/bin/env python3
"""
Solver for AICACTF 2026 Forensics: mfa-fatigue
Recovers the attacker's notes, service account password from IT scripts backup,
and deleted encrypted exfiltration archive (ap_export.zip) from serey_usb.dd.
"""

import argparse
import base64
import io
import os
import re
import subprocess
import struct
import zipfile


def load_disk_image(archive_or_dd: str) -> bytes:
    if archive_or_dd.endswith(".dd"):
        with open(archive_or_dd, "rb") as f:
            return f.read()
    res = subprocess.run(
        ["7z", "x", "-so", archive_or_dd, "evidence/serey_usb.dd"],
        capture_output=True,
        check=True,
    )
    return res.stdout


def fat16_cluster_offset(cluster: int) -> int:
    # Reserved sectors = 4, 2 FATs * 32 sectors = 64, 512 root entries * 32B / 512 = 32 sectors
    # Data region starts at sector 4 + 64 + 32 = 100, 4 sectors/cluster (2048 bytes/cluster)
    data_start_sector = 100
    sectors_per_cluster = 4
    sector = data_start_sector + (cluster - 2) * sectors_per_cluster
    return sector * 512


def solve(target_path: str) -> None:
    dd = load_disk_image(target_path)

    # 1. Read .bash_history (cluster 5 -> offset 0xe000)
    bash_history = dd[fat16_cluster_offset(5) : fat16_cluster_offset(5) + 350].decode(
        "utf-8", errors="replace"
    )
    print("[*] Recovered .bash_history:")
    for line in bash_history.strip().splitlines():
        print(f"    {line}")

    # 2. Read loot/it_scripts_backup.zip (cluster 6 -> offset 0xe800, 745 bytes)
    it_zip_bytes = dd[fat16_cluster_offset(6) : fat16_cluster_offset(6) + 745]
    with zipfile.ZipFile(io.BytesIO(it_zip_bytes)) as zf:
        ps1_text = zf.read("scripts/nightly_sync.ps1").decode("utf-8", errors="replace")

    m = re.search(r"\$c\s*=\s*'([^']+)'", ps1_text)
    if not m:
        raise RuntimeError("Could not find obfuscated password in nightly_sync.ps1")
    obf = m.group(1)
    sync_pw = base64.b64decode(obf[::-1]).decode("utf-8")
    print(f"[*] Recovered MRL\\svc_fs_sync password: {sync_pw}")

    # 3. Recover deleted ap_export.zip from root directory entry (offset 0x8900, cluster 8 -> 0xf800)
    dir_entry = dd[0x8900 : 0x8920]
    first_cluster = struct.unpack_from("<H", dir_entry, 26)[0]
    file_size = struct.unpack_from("<I", dir_entry, 28)[0]
    ap_zip_offset = fat16_cluster_offset(first_cluster)
    ap_zip_bytes = dd[ap_zip_offset : ap_zip_offset + file_size]
    print(
        f"[*] Carved deleted ap_export.zip at cluster {first_cluster} (0x{ap_zip_offset:x}, {file_size} bytes)"
    )

    # 4. Decrypt ap_export.zip using the recovered service password
    with zipfile.ZipFile(io.BytesIO(ap_zip_bytes)) as zf:
        readme = zf.read("README.txt", pwd=sync_pw.encode("utf-8")).decode(
            "utf-8", errors="replace"
        )
        csv_data = zf.read(
            "AP_vendor_master_2026Q3.csv", pwd=sync_pw.encode("utf-8")
        ).decode("utf-8", errors="replace")

    print("[*] Extracted README.txt:")
    for line in readme.strip().splitlines():
        print(f"    {line}")
    print(
        f"[*] Extracted AP_vendor_master_2026Q3.csv ({len(csv_data.splitlines()) - 1} vendor records)"
    )

    flag_match = re.search(r"AICA\{[^}]+\}", readme)
    if not flag_match:
        raise RuntimeError("Flag not found in README.txt")
    print(f"[+] FLAG: {flag_match.group(0)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Solve mfa-fatigue forensics challenge")
    parser.add_argument(
        "path",
        nargs="?",
        default=os.path.join(os.path.dirname(__file__), "mfa-fatigue.7z"),
        help="Path to mfa-fatigue.7z or serey_usb.dd",
    )
    args = parser.parse_args()
    solve(args.path)
