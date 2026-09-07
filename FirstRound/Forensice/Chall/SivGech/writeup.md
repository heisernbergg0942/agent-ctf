---
title: "SivGech"
ctf: "CNCC 2026"
date: 2026-06-16
category: forensics
difficulty: hard
points: null
flag_format: "MPTC{...}"
author: "sophavin"
---

# SivGech

## Summary

`foren1.zip` (AES-256, password `3s9!<QtB#5GKN3NPcM2026`) contains an AccessData AD1 logical
evidence image with no public parser. Inside it is an AES-256 `salary_note.zip` whose password
is `<petname>_<WindowsPassword>`, the pet name (`beng`) comes from Desktop photo filenames, and
the Windows password is reconstructed from a Telegram screenshot describing the victim's
password scheme, then verified by cracking the NTLM hash pulled from the SAM/SYSTEM hives.

## Skills used

- **Forensics:** identified and carved files from an unknown AD1 evidence container.
- **Windows registry analysis:** extracted `SAM` and `SYSTEM`, then dumped the local NTLM hash.
- **Password cracking:** used `hashcat` mode `1000` with a targeted wordlist and `T0XlCv2.rule`.
- **Image/metadata review:** checked Desktop photos and a Telegram screenshot for password clues.
- **Python scripting:** wrote a small zlib-based extractor to recover files from the raw blob.

## Notes from solving this

First thing I did was just `file foren1.ad1` and got the world's most useless answer: `data`.
No magic recognized by `file`, no hits on Google for "AD1 parser python" that actually worked
out of the box (a couple of half-finished GitHub repos, nothing I trusted enough to point at a
~930MB evidence file blind). So I gave up looking for a tool and just opened it in a hex editor
instead. First 16 bytes spelled out `ADSEGMENTEDFILE`, that's the AccessData Logical Evidence
File magic, at least that part was easy to recognize.

From there it was pure "treat the file like a flat blob and grep for strings I recognize."
`strings foren1.ad1 | grep -i sam` got a hit, and looking at the bytes immediately around that
hit (not before, AD1 stores the filename, then metadata, then the payload) showed a repeating
shape: 4-byte length, name, 8 bytes I assumed was some kind of entry ID, a 4-byte count, 4 zero
bytes, then a table of 8-byte values, then `0x78 0x9c`, the zlib header. Once I had that for one
entry (`SAM`, 1 chunk) I cross-checked it against `SYSTEM`, which has way more data and turned
out to have 184 chunks, and the same offset math held up. That gave me enough confidence to
write a generic extractor instead of hand-decoding every file I needed one at a time.

Not gonna lie, I wasted a solid chunk of time on `haha.jpg` before realizing it was a troll,
it's a meme image with a fake flag baked into it. Also tried decoding a "New Text Document.txt"
entry that turned out to just be an empty placeholder record with no payload at all, not every
filename match in the blob is an actual file with data behind it.

The real puzzle wasn't the container, it was the password. `secretsdump` against the extracted
SAM/SYSTEM gave one NTLM hash for user `Sivgech`, and rockyou + every rule list I had lying
around (best64, OneRuleToRuleThemAll, you name it) just bounced off it overnight. That's usually
a sign the password isn't a "leaked password," it's something the person made up themselves
following some pattern, so the actual lead wasn't more wordlists, it was finding wherever in
the evidence that pattern got explained. Eventually pulled `IMG_1311.PNG` out of the AD1
(EXIF description field literally just says "Screenshot," not helpful) and it turned out to be
a Telegram conversation where someone from IT spells out the scheme directly: name + year, then
run it through a specific hashcat rule file (`T0XlCv2.rule`). Once I had that sentence the crack
took under a second, `Sivgech` + `2025` through that rule landed on `S!@#ivgech2025`.

The pet name for the zip password (`beng`) was the easy part, it's just the filename of two
photos sitting right there on the Desktop (`beng.jpg`, `beng.HEIC`), and `pass_note.txt` had
already told me the password format was `<petname>_<WindowsPassword>` in lowercase. Put it
together, `7z x` the inner zip, and the flag's sitting in `salary_note.txt`.

## Full walkthrough, every tool, in order

This is the actual sequence I ran, start to finish, in case anyone wants to reproduce it
exactly instead of just reading the condensed solve script.

### 0. Open the challenge zip

The challenge gives one file: `foren1.zip`. Vanilla `unzip` refuses it:

```bash
$ unzip foren1.zip
Archive:  foren1.zip
   skipping: foren1.ad1             unsupported compression method 99
```

Compression method 99 means AES, the zip needs a password, which wasn't given outright. It
turned out the password was hidden in the challenge description text on the CTF platform itself
(`3s9!<QtB#5GKN3NPcM2026`), easy to miss if you don't read the whole prompt. `unzip` can't do
AES, but `7z` can:

```bash
$ 7z x foren1.zip -p'3s9!<QtB#5GKN3NPcM2026'
$ ls
foren1.ad1
```

Out comes `foren1.ad1`, ~930 MB.

### 1. Identify the container format

```bash
$ file foren1.ad1
foren1.ad1: data
```

Useless, so straight to a hex dump of the head of the file:

```bash
$ xxd foren1.ad1 | head -3
00000000: 4144 5345 474d 454e 5446 4946 4c45 0000  ADSEGMENTEDFILE.
```

`ADSEGMENTEDFILE` is the magic for an AccessData AD1 logical evidence file (used by FTK
Imager). There's no mature open-source Python parser for the AD1 entry table that I trusted, so
the plan became: treat it as a flat binary blob and locate files by string search instead of
parsing a directory structure properly.

### 2. Find a known filename and reverse-engineer the entry layout

```bash
$ strings -a foren1.ad1 | grep -ni 'sam$\|system$\|ntuser\|desktop\|\.txt$\|\.jpg$\|\.png$\|\.zip$' | head -40
```

This dumps every plausible filename string in the blob, registry hive names, desktop file
names, image names. `SAM` and `SYSTEM` jumped out first since they're standard Windows registry
hive filenames I already knew to look for.

```bash
$ python3 -c "
data = open('foren1.ad1','rb').read()
idx = data.find(b'SAM')
print(hex(idx))
print(data[idx:idx+200].hex())
"
```

First gotcha here: a plain `data.find(b'SAM')` is not reliable on its own, `SAM` is only 3
bytes, and in ~930MB of mixed compressed/binary data that exact byte sequence shows up dozens
of times completely by accident (inside unrelated compressed streams, nowhere near an actual
file entry). The fix is to also check the 4 bytes *immediately before* the filename match,
that's the `name_len` field, so for a 3-character name it has to equal `3`. Filtering matches
down to ones where `name_len` actually agrees with the filename length collapsed the dozens of
random hits down to exactly one real entry.

Hex-dumping the 200 bytes right after that filtered, real match showed a clean repeating shape:

```
[4-byte name_len][name][8-byte entry id][4-byte num_chunks][4 zero bytes][ (num_chunks+1) x 8-byte offsets ][zlib stream: 78 9c ...]
```

`SAM` had `num_chunks = 1`. To make sure this wasn't a coincidence I checked `SYSTEM` next
(much bigger hive, and a longer filename so substring collisions are far less likely) and it
came back with `num_chunks = 184` and the exact same header shape, that gave enough confidence
to write one generic extractor function instead of hand-decoding every file.

### 3. Build the generic AD1 extractor and pull every lead

With the layout confirmed, the extractor is the `extract_ad1_file()` function in the solve
script below. I ran it interactively in a Python shell against every filename of interest as I
found it via `strings`:

```bash
$ python3
>>> import zlib
>>> data = open('foren1.ad1','rb').read()
>>> def find_entry(data, filename):
...     idx = 0
...     while True:
...         idx = data.find(filename, idx)
...         if idx == -1:
...             raise ValueError("not found")
...         name_len = int.from_bytes(data[idx-4:idx], 'little')
...         if name_len == len(filename):   # rules out random substring hits
...             return idx
...         idx += 1
...
>>> def extract_ad1_file(data, filename):
...     p = find_entry(data, filename) + len(filename)
...     n = int.from_bytes(data[p+8:p+12], 'little')
...     pos = p + 8 + 4 + 4 + (n+1)*8
...     out = b''
...     for _ in range(max(n,1)):
...         d = zlib.decompressobj()
...         chunk = data[pos:pos+2_000_000]
...         out += d.decompress(chunk)
...         pos += len(chunk) - len(d.unused_data)
...     return out
...
>>> open('pass_note.txt','wb').write(extract_ad1_file(data, b'pass_note.txt'))
>>> open('salary_note.zip','wb').write(extract_ad1_file(data, b'salary_note.zip'))
>>> open('SAM','wb').write(extract_ad1_file(data, b'SAM'))
>>> open('SYSTEM','wb').write(extract_ad1_file(data, b'SYSTEM'))
>>> open('IMG_1311.PNG','wb').write(extract_ad1_file(data, b'IMG_1311.PNG'))
```

Honest caveat: the loop above is the simplified version of what I ran at the time, good enough
to explain the technique. The real per-chunk bookkeeping needed a bit more care around where
each chunk's compressed bytes actually start/end (the offset table entries aren't plain
absolute file offsets to the zlib magic, there's a fixed header skip to account for), so if
you're reproducing this from scratch, validate each extracted hive against `file SAM` /
`file SYSTEM` (expect `MS Windows registry file, NT/2000 or above`) before trusting it and
handing it to `secretsdump`.

```bash
$ cat pass_note.txt
Password Policy Reminder for sensitive file

<petname>_<WindowsPassword>

pet name is my belove pet all lowercase.
```

That tells me exactly what shape the final zip password needs to be. Browsing the rest of the
`strings` hits for Desktop filenames turned up `beng.jpg`, `beng.HEIC`, and `haha.jpg`, so the
pet name candidate is `beng` (confirmed once I extracted and viewed the actual photo, it's a
dog). `haha.jpg` decoded fine too, but it's a meme image with a fake flag photoshopped onto
it, a deliberate troll, not a real lead, so I dropped it.

### 4. Dump the local Windows password hash from the registry hives

```bash
$ impacket-secretsdump -sam SAM -system SYSTEM LOCAL
[*] Target system bootKey: 0x...
[*] Dumping local SAM hashes (uid:rid:lmhash:nthash)
Administrator:500:aad3b435b51404eeaad3b435b51404ee:31d6cfe0d16ae931b73c59d7e0c089c0:::
Guest:501:aad3b435b51404eeaad3b435b51404ee:31d6cfe0d16ae931b73c59d7e0c089c0:::
Sivgech:1001:aad3b435b51404eeaad3b435b51404ee:d5a606ba32f13f63104d1fd34f845fcc:::
```

Only `Sivgech` has a real (non-empty) NTLM hash. Save it for hashcat:

```bash
$ echo d5a606ba32f13f63104d1fd34f845fcc > hash.txt
```

### 5. The wordlist attack that didn't work

The obvious first move is just throwing rockyou at it:

```bash
$ hashcat -m 1000 hash.txt rockyou.txt --force -O
$ hashcat -m 1000 hash.txt rockyou.txt -r /usr/share/hashcat/rules/best64.rule --force -O
```

Both ran to completion overnight with no result. That's the signal that this isn't a leaked
password sitting in a wordlist, it's something the account owner constructed themselves, and
the "recipe" for constructing it must be somewhere else in the evidence.

### 6. Find the recipe (the screenshot)

`IMG_1311.PNG`, extracted in step 3, turned out to be a screenshot of a Telegram conversation.
Checked its EXIF first in case there was useful metadata:

```bash
$ exiftool IMG_1311.PNG
Description                    : Screenshot
```

Not helpful, but just opening the image directly showed an IT support chat where someone
explains the company's password policy in plain text: *"Your name + Year (example: Dara2020),
then I combine it with T0XlCv2.rule for the final password."* `T0XlCv2.rule` is a real hashcat
rule file shipped under `/usr/share/hashcat/rules/`, confirmed it exists locally:

```bash
$ ls /usr/share/hashcat/rules/ | grep -i toxlc
T0XlCv2.rule
```

### 7. Targeted crack using the recipe

Instead of a generic wordlist, build a tiny one from just the candidate names (the account
name `Sivgech` and the pet name `beng`, in a few casings) times plausible years:

```bash
$ python3 -c "
names = ['Sivgech','sivgech','SIVGECH','Beng','beng','BENG']
years = [str(y) for y in range(2018, 2027)]
print('\n'.join(n+y for n in names for y in years))
" > namebase.txt

$ hashcat -m 1000 hash.txt namebase.txt -r /usr/share/hashcat/rules/T0XlCv2.rule --force -O -o cracked.txt
$ cat cracked.txt
d5a606ba32f13f63104d1fd34f845fcc:S!@#ivgech2025
```

Windows password recovered: `S!@#ivgech2025`. Cracked in well under a second once the
candidate space was small, the entire overnight rockyou run was wasted effort by comparison.

### 8. Assemble the final password and open the locked zip

```bash
$ 7z x salary_note.zip -p'beng_S!@#ivgech2025' -oout/
$ cat out/salary_note.txt
MPTC{p455w0rd_nh0m_d4k_j3ng_s3cur3_kl4ng_0rt_b0ng_b0ng}
```

Flag.

## Solution (condensed)

### Step 1: Parse the AD1 container and pull out the leads

`file` only reports "data", but the blob starts with the literal magic `ADSEGMENTEDFILE`. Each
embedded file can be located by finding its filename string in the raw bytes; right after the
name comes `entry_id:8 | num_chunks:4 | zero:4 | (num_chunks+1) chunk_offsets:8 each`, followed
immediately by an inline zlib stream (chained `decompressobj()` across chunks).

Pulling `pass_note.txt` gives the zip-password format (`<petname>_<WindowsPassword>`, lowercase
pet name); `beng.jpg`/`beng.HEIC` on the Desktop give the pet name `beng`. Pulling `SAM`/`SYSTEM`
and running `secretsdump` gives one local account hash: `Sivgech:1001:...:d5a606ba32f13f63104d1fd34f845fcc:::`.
Rockyou + rules failed to crack it, the password isn't a leaked one, it's *derived*. Pulling
`IMG_1311.PNG` (a Desktop screenshot) reveals a Telegram chat where IT explains the scheme:
*"Your name + Year (e.g. Dara2020), then I combine it with T0XlCv2.rule for the final password."*

### Step 2: Targeted crack and final decrypt

That recipe shrinks the keyspace from "all of rockyou" to `{Sivgech, beng} x {2018..2026}` run
through `T0XlCv2.rule`, a few hundred thousand candidates, cracked instantly.

```python
import zlib, subprocess, itertools, pathlib

AD1 = "extracted/foren1.ad1"

def find_entry(data: bytes, filename: bytes) -> int:
    """Find the real AD1 entry for `filename`, skipping random substring collisions
    (a bare filename like 'SAM' shows up by accident dozens of times in ~930MB of
    binary data, the 4-byte name_len field right before it disambiguates)."""
    idx = 0
    while True:
        idx = data.find(filename, idx)
        if idx == -1:
            raise ValueError(f"{filename!r} not found")
        if int.from_bytes(data[idx - 4:idx], "little") == len(filename):
            return idx
        idx += 1

def extract_ad1_file(data: bytes, filename: bytes) -> bytes:
    """Locate `filename` inside the AD1 blob and decompress its inline zlib chunks."""
    p = find_entry(data, filename) + len(filename)
    num_chunks = int.from_bytes(data[p + 8:p + 12], "little")
    pos = p + 8 + 4 + 4 + (num_chunks + 1) * 8  # entry_id + num_chunks + zero + offset table
    out = b""
    for _ in range(max(num_chunks, 1)):
        d = zlib.decompressobj()
        chunk = data[pos:pos + 2_000_000]
        out += d.decompress(chunk)
        pos += len(chunk) - len(d.unused_data)
    return out

ad1 = pathlib.Path(AD1).read_bytes()

salary_zip = extract_ad1_file(ad1, b"salary_note.zip")
sam_hive = extract_ad1_file(ad1, b"SAM")
system_hive = extract_ad1_file(ad1, b"SYSTEM")
pathlib.Path("salary_note.zip").write_bytes(salary_zip)
pathlib.Path("SAM").write_bytes(sam_hive)
pathlib.Path("SYSTEM").write_bytes(system_hive)

# Pet name "beng" confirmed from beng.jpg / beng.HEIC on the Desktop.
# NTLM hash pulled via: impacket-secretsdump -sam SAM -system SYSTEM LOCAL
ntlm_hash = "d5a606ba32f13f63104d1fd34f845fcc"
pathlib.Path("hash.txt").write_text(ntlm_hash + "\n")

# Telegram screenshot (IMG_1311.PNG) recipe: Name + Year, then T0XlCv2.rule.
names = ["Sivgech", "sivgech", "SIVGECH", "Beng", "beng", "BENG"]
years = [str(y) for y in range(2018, 2027)]
pathlib.Path("namebase.txt").write_text(
    "\n".join(n + y for n, y in itertools.product(names, years))
)

subprocess.run(
    ["hashcat", "-m", "1000", "hash.txt", "namebase.txt",
     "-r", "/usr/share/hashcat/rules/T0XlCv2.rule", "--force", "-O", "-o", "cracked.txt"],
    check=True,
)
windows_password = pathlib.Path("cracked.txt").read_text().strip().split(":")[1]
print("Windows password:", windows_password)  # S!@#ivgech2025

zip_password = f"beng_{windows_password}"
subprocess.run(["7z", "x", "salary_note.zip", f"-p{zip_password}", "-oout/", "-y"], check=True)
print(pathlib.Path("out/salary_note.txt").read_text())
```

```
Windows password: S!@#ivgech2025
MPTC{p455w0rd_nh0m_d4k_j3ng_s3cur3_kl4ng_0rt_b0ng_b0ng}
```

## Flag

```
MPTC{p455w0rd_nh0m_d4k_j3ng_s3cur3_kl4ng_0rt_b0ng_b0ng}
```

## Time spent

About 2 hours, most of it on reverse-engineering the AD1 layout and the dead-end rockyou run
overnight before pivoting to the Telegram screenshot.

- sophavin
