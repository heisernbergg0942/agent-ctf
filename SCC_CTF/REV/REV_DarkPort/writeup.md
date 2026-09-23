# Dark Port

## Category
Reverse Engineering — custom binary network protocol ("Something is listening on a port in the
corner of the range... it still does what it was built to do. Work out what it speaks, then say
the right thing.")

## Status
**SOLVED.**

## Target
`ec2-16-146-117-69.us-west-2.compute.amazonaws.com:9001` (ephemeral AWS box — may be offline by
now; pass host/port as arguments to `solve.py`).

## Summary
The service speaks a custom binary frame protocol with magic `DK`. The flag is **not** the
recovered transform key — it is a fixed plaintext the server returns *encrypted* via a
post-authentication command (`0x05 "FLAG"`), decrypted with the inverse of the same keyed
byte-wise transform used for authentication.

**Flag:** `flag{d4rk_p0rt_e623d07703}`

## Stage 1 — Reconnaissance
- Empty input → no response (server waits).
- `"hello"` → a 9-byte **binary** response (the hint: "it is not text").
  ```
  SEND: hello
  RECV: 44 4b 01 06 00 01 01 bf d4
  ```
- First two bytes `44 4b` = ASCII `"DK"` — magic value ("DarK"). The response is an error frame.

## Stage 2 — Protocol framing
Sending deliberately malformed data and reading the error responses exposed the frame layout:

```
44 4b | version:u8 | type:u8 | length:u16be | payload | crc16:u16be
```

- Magic: `44 4b` (`DK`)
- Version: `01`
- Type: command/response code
- Length: big-endian payload length
- Checksum: **CRC-16/CCITT-FALSE** (poly `0x1021`, init `0xFFFF`, no reflect, xorout `0`),
  computed over `version ‖ type ‖ length ‖ payload` (everything after the magic, before the CRC).

**How the CRC was cracked:** a frame with a wrong checksum returns error `03`, and the server
**leaks the expected CRC in the error payload**. With several `(frame, expected-CRC)` pairs, the
algorithm was identified as CCITT-FALSE over the non-magic portion.

### Error codes (response type `0x06`)
| code | meaning |
|---|---|
| 01 | bad magic |
| 02 | bad version |
| 03 | bad checksum (leaks expected CRC) |
| 04 | bad length |
| 05 | unknown command / unsupported state |
| 06 | bad proof |

### Commands discovered
| type | direction | behavior |
|---|---|---|
| 01 | C→S | request challenge (requires exactly 4 bytes) |
| 02 | S→C | challenge response (4 bytes) |
| 03 | C→S | authentication proof |
| 04 | S→C | success (empty) |
| 05 | C→S | flag request (payload `"FLAG"`) |
| 06 | S→C | error |
| 07 | C→S / S→C | transform oracle (unauthenticated) |

## Stage 3 — The transform oracle (0x07)
The unauthenticated `0x07` command echoes its input through a deterministic, byte-wise, **keyed**
transform:

```
T(00 00 00 00 ...) = 84 27 60 f4 94 86 24 df c4 67 a0 35 ...
```

Analyzing single-byte and multi-byte inputs revealed the transform is position-dependent and
keyed:

```
T(x)[i] = ROL8(((x[i] ^ KEY[i % 8]) + i) & 0xff, 3)
```

For zero input, `T(0)[i] = ROL8(KEY[i%8] + i, 3)`, so the key is recoverable directly:

```
KEY[i] = (ROR8(keystream[i], 3) - i) & 0xff
keystream = 84 27 60 f4 94 86 24 df
KEY       = 90 e3 0a 9b 8e cb 7e f4
```

Verified by reproducing several random oracle outputs byte-for-byte.

**Note:** the position-dependent `+ i` (integer addition, not XOR) is what made positions 1–7
appear "nonlinear" when viewed naively as independent per-position S-boxes in an earlier analysis
pass — that pass never isolated the `+ i` term, which is why ~1,500 auth probes against a
mis-modeled transform all failed with error 06.

## Stage 4 — Authentication
Authentication proves knowledge of the transform (and thus the key):

```
C → S : 0x01 + client_nonce (4 bytes)
S → C : 0x02 + challenge    (4 bytes)
C → S : 0x03 + T(challenge ‖ client_nonce)   (8 bytes)
S → C : 0x04 (empty)   ← success
```

The challenge is fixed per connection and random across connections. A wrong proof yields error
`06`; the correct 8-byte proof yields `0x04`.

## Stage 5 — Flag delivery
After authentication, the connection stays open. Scanning post-auth opcodes revealed:

- `0x05 + "FLAG"` (uppercase, exactly 4 bytes) → response type `0x05` with a 26-byte payload.
- `0x05 + "flag"` (lowercase) → error `05`. **The command is case-sensitive.**

The 26-byte payload is the flag encrypted with the same transform `T`:

```
ciphertext = b7 84 6b ff cf a5 82 6c 18 2e 24 b5 40 66 79 05 b5 17 5a 90 96 88 fa de dd bd 51
```

Decrypting with the inverse transform:

```
T⁻¹(y)[i] = ((ROR8(y[i], 3) - i) & 0xff) ^ KEY[i%8]
```

gives:

```
66 6c 61 67 7b 64 34 72 6b 5f 70 30 72 74 5f 65 36 32 33 64 30 37 37 30 33 7d
flag{d4rk_p0rt_e623d07703}
```

## Reproduce
```bash
python3 solve.py [host] [port]
# Expected stdout: flag{d4rk_p0rt_e623d07703}
```

## Key takeaways
- The server leaks its own expected CRC on checksum failure — this reveals the frame checksum
  algorithm for free.
- The `0x07` oracle is a **chosen-plaintext oracle** for a keyed byte-wise transform; zero-input
  gives the keystream directly, yielding the key with no brute force.
- The recovered key `90e30a9b8ecb7ef4` is **not** the flag — it is the transform key. The flag is
  a fixed plaintext delivered encrypted by the post-auth `0x05 "FLAG"` command and must be
  decrypted with `T⁻¹`.
- The earlier (superseded) analysis mis-modeled the transform as 8 independent per-position
  S-boxes and missed the `+ i` integer-addition term, which is why every "S-box" looked
  nonlinear/inconsistent under a fixed-filler recovery procedure, and why the whole `0x03` auth
  hunt (nonce transforms, hashes, dictionary words, ~1,500 probes) came up empty — it was probing
  the right opcode with the wrong function.

## Flag
```
flag{d4rk_p0rt_e623d07703}
```
