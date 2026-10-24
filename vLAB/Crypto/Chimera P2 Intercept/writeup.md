# Chimera P2: Intercept

## Category
Crypto — vLAB Operation Chimera, Phase 2

## Summary
`http://172.17.2.11/` exposes `GET /oracle?data=<hex>` which returns
`hex(AES-ECB(prefix || data || token))` — a classic ECB encryption oracle
where the attacker controls a chosen-plaintext segment sandwiched between
a fixed prefix and a fixed secret suffix (the flag/token). Because AES-ECB
encrypts identical 16-byte blocks identically, this allows full
byte-at-a-time recovery of the secret suffix without ever knowing the key.

## Steps
1. Probed `data=` with increasing counts of a repeated byte and watched
   the ciphertext length grow in 16-byte steps — confirmed AES-ECB with a
   16-byte block size, and found the length jumps at `data_len=11` and
   `data_len=27`, giving `prefix_len + token_len ≡` a block boundary at
   those points.
2. Found the exact prefix length (42 bytes) by sending `pad * 'A' + 2*BS *
   'B'` for `pad = 0..15` and looking for the first adjacent duplicate
   ciphertext block (the classic prefix-length probe): `pad=6` produced
   adjacent identical blocks at block index 3 → `prefix_len = 3*16 - 6 =
   42`.
3. Derived `token_len = 43` from the response-length jump table
   (`96 = prefix_len(42) + data_len(10) + token_len` boundary case).
4. Ran the standard byte-at-a-time ECB attack: for each unknown token
   byte, padded `data` so the target byte lands as the last byte of a
   full ciphertext block, then brute-forced values `0..255` appended
   after the known prefix of the token until the resulting block matched
   the oracle's reference block for that filler-only request.
5. Recovered the full 43-byte token: `vLAB{crypto-extreme-intercept_fe63f6bc920c}`.
6. Submitted via the portal → **FLAG CAPTURED**.

Note: the attack ran through the `docker exec vlab python3 ...` network
path (VPN container), ~256 requests per unknown byte worst case; it
stalled once mid-run (killed by an outer timeout at byte 40/43) and was
resumed from the partially-recovered prefix.

## Reproduce
```bash
# From inside the VPN-connected docker container (vlab) with network
# access to 172.17.2.11:
python3 solve.py
# [+] FLAG: vLAB{crypto-extreme-intercept_fe63f6bc920c}
```

## Flag
vLAB{crypto-extreme-intercept_fe63f6bc920c}
