# Signal Noise

## Category
Reverse

## Summary
Custom binary daemon `sigserv` listening on `:9999`. The protocol is a hand-rolled challenge/response
handshake where every field is obfuscated with a single-byte XOR of `0x5a`; reversing the framing is
enough to request the flag.

## Steps
1. Send the literal `SIGN` to open the session. The server replies `ACK\x00` followed by an 8-byte
   challenge, where each byte is `nonce[i] ^ 0x5a`.
2. Echo the challenge back verbatim; the server answers `AUTH` once it matches.
3. Send `GETFLAG` XORed byte-wise with `0x5a`.
4. The server responds `FLAG` + length + the flag XORed with `0x5a`; un-XOR to recover plaintext.

## Reproduce
```bash
python3 vLAB/ReverseEnginner/Signal Noise/solve.py
```

## Flag
vLAB{s1gn4l_d3c0d3d}
