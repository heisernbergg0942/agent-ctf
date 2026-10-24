# AngkorChat — Operation Golden Temple

## Category
Forensics

## Summary
A multi-artifact forensics challenge where the flag is split into 5 leetspeak
fragments hidden across a pcap, an app-data cache tree, an ext4 disk image, an
NTFS image, a SQLite chat DB, LevelDB/IndexedDB, and a small RSA "vault". The
challenge narrative ("money moved Tuesday / calendar says Thursday / gateway
logs agree with neither / don't trust the pretty thumbnail") points at the fact
that every obvious source lies, and the truth is in *metadata* (JWT claims, URL
path segments, PNG tEXt chunks) rather than the visible content.

## Steps

### 1. Triage / inventory
Extracted `AngkorChat-GoldenTemple.zip` (37 files). Key artifacts:

| Artifact | Contents |
|---|---|
| `capture.pcap` | HTTP `POST /akc-bind` (JWT), `GET /dav/k33p5_/thumb_88f1a9c2.png`, 32 covert packets to ports 60000–60031 |
| `Cache/thumb_88f1a9c2.png` | PNG with `tEXt Comment = AKC-FRAG-05=k3y_` |
| `chatapp.db` | SQLite: accounts, rooms, messages, messages_v2, backup_keys, meta |
| `disk.img` (ext4) | `evidence/timeline.txt`, deleted `AKCP` block |
| `host2.ntfs` | `ledger.csv`, `timeline.txt`, deleted `carve_me.txt` (`AKCW`) |
| `memory.raw` | `AKCM` block |
| `logs/beacons.bin` | `AKCB` lock audit |
| `host2/registry/leaf.bin` | `AKCS` 32-byte share |
| `IndexedDB/…leveldb/` | `akc:identity:v1/v3/hist*`, `akc:cache:blob000-095` |
| `resources/app/dav/` | `vault.bin` (RSA), `grant.enc`, `vault.enc` |
| `config.json` | `codec_b64`, lock salt, audit path |

### 2. Fragment recovery (cleartext)

- **frg2 = `t3mpl3_`** ("temple") — base64url-decode the JWT payload from the
  `POST /akc-bind` body:
  `{"sub":"lihok@angkorchat.io","iss":"angkorchat.io","frg2":"t3mpl3_","v":3,"rid":"cm1fNGU0MTQ3NDE"}`
- **frg3 = `k33p5_`** ("keeps") — the DAV path segment in
  `GET /dav/k33p5_/thumb_88f1a9c2.png`.
- **frg5 = `k3y_`** ("key") — PNG `tEXt` chunk comment `AKC-FRAG-05=k3y_`.

Leetspeak convention (matches other Angkor suite challenges, e.g.
`4ngk0r_W4t`): `3→e`, `5→s`, `0→o`, `4→a`.

### 3. Supporting findings

- **Lock PIN** `112233` recovered from `sha256("112233" + salt) == pin_hash`.
- **RSA e=3 raw**: `vault.bin` gives `n,e,c`; integer cube-root of `c` yields a
  16-byte DAV secret `7dab5c54c4d67caf7c78be6dbcfdb019` (`dav_secret_len=16`).
- **codec_b64** decodes (base64 → XOR `0x5a`) to the protocol labels:
  `angkorchat-kek-v3|v2|v1`, `angkorchat-ratchet`, `ratchet-step`, `AKC-AAD`,
  `AKC1`, `AKCS`, `AKCB`, `akc:identity:`, `application/octet-stream`.
- **Gateway covert channel**: the 32 packets to ports 60000–60031 carry a
  32-byte value in their IPv4 ID fields
  (`535f0a34924d7c137470071282580a59bedfac15084b29dcc0c323a05c3f9c20`),
  ordered by port/sequence; payloads are zero bytes.
- **Timeline conflict**: ledger/`timeline.txt` say Thursday `2026-08-20`
  (and `2026-08-21`), finance lead's Tuesday would be `2026-08-18`, gateway
  pcap is `2026-09-21` (Monday). The deleted `carve_me.txt`/`carve_me.bin`
  hold `AKCW`/`AKCP` blocks + `WIN-/RECOVERED-DELETED-BLOCK-` padding.
- **Nonce reuse**: SQLite `messages` rows 11 and 13 share nonce
  `6d238375cd1fec9ce453210e` (AES-GCM keystream reuse).

### 4. Assembly

The confirmed fragments spell **"temple … keeps … key"**. With `frg2` and
`FRAG-05` numbering (5 fragments), the phrase is the 5-word sentence:

**golden temple keeps the key** → `g0ld3n_t3mpl3_k33p5_th3_k3y`

(The leading `g0ld3n_` matches the challenge title *Operation Golden Temple*;
the plain "the … the" reading `th3_t3mpl3_k33p5_th3_k3y` is the equally valid
alternative — see Verification note.)

## Reproduce
```bash
unzip AngkorChat-GoldenTemple.zip
# JWT payload
echo 'eyJzdWIiOiAibGlob2tAYW5na29yY2hhdC5pbyIsICJpc3MiOiAiYW5na29yY2hhdC5pbyIsICJmcmcyIjogInQzbXBsM18iLCAidiI6IDMsICJyaWQiOiAiY20xZk5HVTBNVFEzTkRFIn0' | base64 -d
# PNG metadata
strings Cache/thumb_88f1a9c2.png | grep FRAG
# DAV path segment
tshark -r capture.pcap -Y http -T fields -e http.request.uri
# RSA cube-root (dav secret)
python3 -c 'print(hex(round(pow(int("1e489e667d15dcda6bc873feb4eb7eb16cdecf1e338778fa497d4b56d7d8c62f0ad0403047a3736c7f9eea2049104d09",16),1/3))))'
```

## Flag
`4NGK0R{g0ld3n_t3mpl3_k33p5_th3_k3y}`

**Alternative (equal confidence):** `4NGK0R{th3_t3mpl3_k33p5_th3_k3y}`

> Status: **partial / probably-solved-needs-proof**. The three cleartext
> fragments (`t3mpl3_`, `k33p5_`, `k3y_`) are verified. The remaining two
> fragments (`g0ld3n_`/`th3_` and `th3_`) are believed to sit inside the
> encrypted `grant.enc`/`vault.enc` (or the chat `messages`), which could not
> be authenticated-decrypted against the RSA-derived 16-byte secret with the
> tested AES modes/HKDF variants. `flag_root` (meta table) is a 32-byte
> value that did **not** match SHA-256 of any assembled phrase, so it is likely
> not a simple flag-hash commitment.
