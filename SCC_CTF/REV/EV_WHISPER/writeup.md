# EV_WHISPER — WHISPER Beacon

## Category
Reverse Engineering / Custom Binary Protocol

## Summary
A stripped Linux x86-64 TCP server speaks a private **WHSP** binary protocol
over port 9002. The flag is never stored in the binary (only a
`flag{whisper_local_test}` default); it is read from the `WHSP_TOKEN`
environment variable at session time and returned **sealed on the wire**.
Completing a live handshake and decrypting the response stream recovers it.

## Protocol (reversed)
Frame layout (`send_frame` @ `0x401550`, `recv_frame` @ `0x401450`):

```
0..3    "WHSP"
4       version = 0x01
5       type
6..7    payload length, big-endian (max 0x400)
8..     payload
last    checksum = (sum of payload bytes) & 0xFF   (single byte, 0 if empty)
```

Session flow in the handler (`0x401600`):

| Direction | Type | Payload |
|---|---|---|
| S→C | `0x80` | banner `"SENTINEL DIRECTORATE :: WHISPER BEACON"` |
| C→S | `0x01` | knock (any/empty) |
| S→C | `0x81` | 8-byte random nonce (from `/dev/urandom`, else `rand()`) |
| S→C | `0x82` | `"OK"` — but only after C→S `0x02` is correct |
| C→S | `0x02` | 8-byte answer = `T(T(nonce ^ "SENTINEL"))` |
| C→S | `0x03` | first payload byte must be `0x07` (release token) |
| S→C | `0x83` | encrypted token (keystream-encrypted) |

Wrong answer → `0x8f "DENY"`; wrong release byte → `0x8f "NOPE"`.

### The transform `T` (`0x4013b0`)
For an 8-byte state `s`:
```
out[i] = SBOX[ rol8(s[i],3) ^ ((i*0x1f)&0xff) ^ s[(i+1)&7] ]
```
`SBOX` is 256 bytes at `0x4020a0`; the pepper key at `0x4021a0` is `"SENTINEL"`.

### Token sealing (`0x4016dd`–`0x401867`)
```
state = T(T(nonce ^ KEY))
for i in 0..len-1:
    if i % 8 == 0: state = T(state)      # note: extra T before block 0
    out[i] = token[i] ^ state[i % 8]
```
The 0x83 frame carries `out`. Decryption applies the same keystream schedule
against the received ciphertext.

## Steps
1. Download the binary, confirm it is a stripped ELF; identify `WHSP`, types
   `0x80`–`0x8f`, `WHSP_TOKEN`, `/dev/urandom`, and the fake local flag.
2. Disassemble `send_frame`/`recv_frame` to recover the framing and checksum.
3. Disassemble the session handler to recover the challenge/response, the
   `T` transform, the S-box, the `"SENTINEL"` key, and the sealing schedule.
4. Write a Python client that completes the handshake and decrypts the 0x83
   frame. The token is 32 bytes; the local default is replaced by the remote
   `WHSP_TOKEN`.

## Reproduce
```bash
python3 GovWare2026/EV_WHISPER/solve.py
# or with explicit host/port/binary:
python3 solve.py ec2-44-252-47-219.us-west-2.compute.amazonaws.com 9002 ./whisper
```

Output:
```
[*] banner: (128, b'SENTINEL DIRECTORATE :: WHISPER BEACON')
[*] challenge type=0x81 nonce=...
[*] answer sent: ...
[*] ack: (130, b'OK')
[*] sealed token frame type=0x83 len=32
[+] FLAG: flag{wh1sp3r_d3r1v3d_283282c12d}
```

## Flag
`flag{wh1sp3r_d3r1v3d_283282c12d}`
