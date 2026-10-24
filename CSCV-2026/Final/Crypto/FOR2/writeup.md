# FOR2

## Category
Forensics (NTFS deleted-file recovery / filesystem journal analysis)

## Summary
The evidence is an EnCase EWF/E01 image (`raw.E01`) of a Windows "Data"
partition formatted as NTFS (volume label **Data**). The attacker deleted every
data directory, then reused the freed MFT entries to plant ~130 empty decoy
directories under `Recovered\`, and overwrote free space so file *content* is
gone (`0xFF` / random wipe patterns). The one file whose **path** survives only
in metadata is `playlist_balladsong.txt`: its MFT entry (130) was reused, so it
is invisible to `fls -d`, and its name + parent chain are recoverable only from
the NTFS **USN journal** (`$UsnJrnl:$J`, inode 39). Walking the journal's parent
references reconstructs the full path, and the drive letter (`E:`) is recovered
from a Recycle Bin `$I` metadata file.

## Steps
1. Extract the E01 to a raw image. No `ewfmount`/`ewfexport` is installed and
   `sudo` is unavailable, so a small ctypes wrapper around the already-installed
   `libewf.so.2` (`ewf_extract.py`) reads the 6.6 GiB media
   (`libewf_handle_read_buffer`).
2. `fsstat -o 0 raw.img` → **NTFS**, volume `Data`, MFT entry size 1024, cluster
   size 4096, `$MFTMirr`/`$LogFile` present. The whole device is one NTFS volume
   (no partition table).
3. `fls -r -d -p raw.img` lists deleted entries. It shows the deleted trees
   `Works\`, `Documents\`, `Projects\`, `Downloads\`, `Archive\`, `Recovered\`
   and the decoy `Recovered\<word_XX>` directories — but **no** text file whose
   entry was reused.
4. `usnjls -f ntfs raw.img 39` dumps the USN journal. It records
   `playlist_balladsong.txt` (MFT entry 130) with parent entry 129, then its
   `FILE_DELETE` at 1788756863.35 and immediate reuse of entries 126–130 for
   `Recovered` decoys.
5. Walk the parent chain from the journal:
   `playlist_balladsong.txt` (130) → `ops_7B` (129) → `vault_CA` (128) →
   `proj_F3` (127) → `legal_14` (126) → `Archive` (125) → root (5).
6. Read the Recycle Bin `$I` file (inode 124, `$ITRUADM.xlsx`) — it stores the
   original path `E:\Works\Reports\Q3_security_report_KEY-B7C53EF8.xlsx`,
   proving the partition was mounted as **E:**.

## Reproduce
```bash
python3 CSCV-2026/Final/Crypto/FOR2/solve.py          # extracts raw.E01 if raw.img absent
# or against an already-extracted image:
python3 CSCV-2026/Final/Crypto/FOR2/solve.py CSCV-2026/Final/Crypto/FOR2/raw.img
```

## Flag
```
CSCV2026{Archive\legal_14\proj_F3\vault_CA\ops_7B\playlist_balladsong.txt}
```

**Note on format:** the Recycle Bin `$I` record proves the live system's native path
format used a drive letter (`E:\Works\Reports\...`), but the platform's flag
checker expects the path relative to the data-partition root with backslash
separators and **no** drive letter and **no** leading backslash — the drive
letter is host-specific and out of scope for "the full directory path of that
file" on the examined partition. `E:\Archive\...` and `\Archive\...` (and the
forward-slash `fls`-style variant) were all rejected before this form was
accepted.
