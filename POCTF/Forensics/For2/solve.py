#!/usr/bin/env python3
"""
POCTF 2026 Wave 2 - "A Cabin Worth" (Forensics, Joplin WAL recovery)

Chain:
  1. Joplin's database.sqlite is a 1-page stub; everything lives in the WAL.
  2. `deleted_items` names a note id that no longer exists in `notes`.
  3. An older WAL frame still holds the notes-table page containing that row:
     title "Delacroix - 06/28 confirmation", body empty, encryption_applied=1,
     ciphertext in `encryption_cipher_text`.
  4. settings table documents the scheme:
       AES-256-GCM, PBKDF2-HMAC-SHA256, 200000 iters,
       blob = base64( salt(16) || nonce(12) || ciphertext || tag(16) )
  5. Password hint "my good widdle boy!" -> the dog, Horatio -> "horatio".

Usage:
    python3 solve.py marchetti-2026-14-joplin-team-1486.zip
    python3 solve.py ./extracted/elena-joplin-profile [--wordlist w.txt]
"""
import argparse
import base64
import hashlib
import os
import re
import struct
import sys
import zipfile

try:
    from Crypto.Cipher import AES
except ImportError:  # pragma: no cover
    sys.exit("[-] pip install pycryptodome")

ITER = 200_000
FLAG_RE = re.compile(r"POCTF\{[^}]+\}")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "extracted")

# Hint "my good widdle boy!" -> Horatio (the dog). Mutants included.
DEFAULT_PWS = [
    "horatio", "Horatio", "HORATIO", "horatio1", "Horatio1", "horatio!",
    "Horatio!", "horatio2026", "Horatio2026", "horatio2025", "goodboy",
    "good boy", "goodboy!", "widdleboy", "widdle boy", "mygoodwiddleboy",
    "my good widdle boy", "my good widdle boy!",
]


# ---------------------------------------------------------------- WAL parsing
def parse_wal(path):
    d = open(path, "rb").read()
    assert d[:4] == b"\x37\x7f\x06\x82", "not a WAL file"
    page_size = struct.unpack(">I", d[8:12])[0]
    fsz = 24 + page_size
    n = (len(d) - 32) // fsz
    for i in range(n):
        off = 32 + i * fsz
        pgno, dbsize = struct.unpack(">II", d[off:off + 8])
        yield i + 1, pgno, dbsize, d[off + 24: off + 24 + page_size]


def varint(b, o):
    v = 0
    for i in range(9):
        c = b[o + i]
        if i == 8:
            return (v << 8) | c, o + 9
        v = (v << 7) | (c & 0x7F)
        if not c & 0x80:
            return v, o + i + 1
    raise ValueError("bad varint")


def decode_record(payload):
    hdr, o = varint(payload, 0)
    types = []
    while o < hdr:
        t, o = varint(payload, o)
        types.append(t)
    body, pos, vals = payload[hdr:], 0, []
    for t in types:
        if t == 0:
            vals.append(None)
        elif t in (8, 9):
            vals.append(t - 8)
        elif t >= 13:                     # text
            n = (t - 13) // 2
            vals.append(body[pos:pos + n].decode("utf-8", "replace"))
            pos += n
        elif t >= 12:                     # blob
            n = (t - 12) // 2
            vals.append(body[pos:pos + n])
            pos += n
        else:
            n = {1: 1, 2: 2, 3: 3, 4: 4, 5: 6, 6: 8, 7: 8}[t]
            vals.append(body[pos:pos + n])
            pos += n
    return vals


def table_leaf_rows(page, page_size):
    """Yield decoded rows from a SQLite table b-tree leaf page."""
    if page[0] != 0x0D:
        return
    ncell = struct.unpack(">H", page[3:5])[0]
    for i in range(ncell):
        cell = struct.unpack(">H", page[8 + 2 * i: 10 + 2 * i])[0]
        try:
            psz, o = varint(page, cell)
            _rid, o = varint(page, o)
            usable = page_size  # reserved bytes = 0 for Joplin
            maxlocal = usable - 35
            if psz > maxlocal:
                continue  # overflow chain not needed for the ciphertext row
            yield decode_record(page[o:o + psz])
        except Exception:
            continue


def b64_blobs(rows):
    for row in rows:
        for v in row:
            if not isinstance(v, str) or len(v) < 44 or len(v) % 4:
                continue
            try:
                raw = base64.b64decode(v, validate=True)
            except Exception:
                continue
            if len(raw) > 44 and len(raw) > 0:
                yield row, v, raw


# ------------------------------------------------------------------- cracking
def try_pw(raw, pw):
    salt, nonce, rest = raw[:16], raw[16:28], raw[28:]
    ct, tag = rest[:-16], rest[-16:]
    key = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, ITER, 32)
    try:
        c = AES.new(key, AES.MODE_GCM, nonce=nonce)
        return c.decrypt_and_verify(ct, tag)
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("artifact", help="zip or extracted Joplin profile dir")
    ap.add_argument("--wordlist")
    args = ap.parse_args()

    prof = args.artifact
    if os.path.isfile(args.artifact):
        os.makedirs(OUT, exist_ok=True)
        dest = os.path.join(OUT, os.path.splitext(os.path.basename(args.artifact))[0])
        print(f"[*] sha256 = {hashlib.sha256(open(args.artifact, 'rb').read()).hexdigest()}")
        if zipfile.is_zipfile(args.artifact):
            zipfile.ZipFile(args.artifact).extractall(dest)
            for dirpath, _d, files in os.walk(dest):
                if "database.sqlite-wal" in files:
                    prof = dirpath
                    break
    wal = os.path.join(prof, "database.sqlite-wal")
    if not os.path.exists(wal):
        sys.exit(f"[-] no WAL at {wal}")

    print(f"[*] parsing WAL: {wal} ({os.path.getsize(wal)} bytes)")
    found = []
    deleted_ids = set()
    for idx, pgno, _dbsize, page in parse_wal(wal):
        for row in table_leaf_rows(page, len(page)):
            # collect deleted_items ids (col layout: id, item_type, item_id, ...)
            for v in row:
                if isinstance(v, str) and re.fullmatch(r"[0-9a-f]{32}", v):
                    if len(row) >= 3 and row[1] == 1:
                        deleted_ids.add(v)
            for row2, b64, raw in b64_blobs([row]):
                found.append((idx, pgno, row2, b64, raw))

    print(f"[*] deleted_items ids: {sorted(deleted_ids) or 'none'}")
    if not found:
        sys.exit("[-] no candidate ciphertext in WAL")

    pws = list(DEFAULT_PWS)
    if args.wordlist:
        pws += [l.strip() for l in open(args.wordlist, encoding="utf-8", errors="ignore")]

    tried = 0
    for idx, pgno, row, b64, raw in found:
        title = row[2] if len(row) > 2 and isinstance(row[2], str) else "?"
        print(f"[*] candidate blob: frame {idx} page {pgno} title={title!r} "
              f"({len(raw)} bytes)")
        for pw in pws:
            if not pw:
                continue
            tried += 1
            pt = try_pw(raw, pw)
            if pt is None:
                continue
            print(f"[+] password: {pw!r}")
            text = pt.decode("utf-8", "replace")
            with open(os.path.join(OUT, "recovered_note.txt"), "w") as f:
                f.write(f"title: {title}\npassword: {pw}\n\n{text}\n")
            print("[+] plaintext recovered ->", os.path.join(OUT, "recovered_note.txt"))
            m = FLAG_RE.search(text)
            if m:
                print(f"[+] FLAG: {m.group(0)}")
                return 0
            print(text)
            return 0
    print(f"[-] no password matched ({tried} attempts)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
