# Incunabula

## Category
Crypto

## Summary
A **multiplicative Merkle–Hellman-style knapsack** ("incunabula" = the earliest printed
books, i.e. one of the earliest public-key constructions). The public key is
`roots[i] = primes[i]^(1/s) mod p` where `primes` are the first 64 primes and `s` is the
secret trapdoor (`gcd(s, p−1) = 1`). A 64-bit plaintext block `x` is encrypted as the
**subset product** `c = ∏ roots[i]^bit_i(x) mod p`; the holder of `s` decrypts with
`c^s = ∏ primes[i]^bit_i` and then reads each bit via `gcd(primes[i], c^s)`. Without `s`,
recovering `x` is a 64-bit subset-product/knapsack instance.

The flag is 72 bytes = `FlagY{` + 64 lowercase-hex chars + `}\n`, split into 9 little
64-bit blocks. Because the flag is ASCII, **each byte of every block carries only ~4 bits
of entropy**, so the subset product factors cleanly into 8 per-byte contributions and a
**byte-level meet-in-the-middle** (4+4 or 3+3 split) collapses the search from 2^64 to a
few 16^4 table lookups. Knowing the `FlagY{…hex…}\n` shape lets each block be solved with
a per-byte alphabet of 1 (fixed char) or 16 (hex digit) symbols — a couple of seconds total.

The only reason the shipped `solve.py` stalled is that it searched printable-ASCII
alphabets (`0x20..0x7f`) and **none of its tiers contains the trailing newline `0x0a`**,
so the final block (`6 hex + }\n`) could never match.

## Steps
1. **Recognize the scheme.** `roots[i]^s = primes[i] mod p`, so `c = ∏ roots[i]^b_i` and
   `decrypt` computes `c^s` then `gcd(primes[i], c^s)` to recover each bit. The trapdoor
   `s` is hidden; the public key is a multiplicative knapsack with the (superincreasing
   in product terms) prime list as the secret superincreasing sequence.
2. **Exploit per-byte entropy.** `encrypt` XORs nothing across bytes: `bit_i` sits at
   position `i = 8·j + k`, i.e. byte `j` (0 = LSB) of the block governs `roots[8j..8j+7]`.
   Define `E(j, v) = ∏_{k=0..7} roots[8j+k]^bit_k(v) mod p`; then
   `c = ∏_{j=0..7} E(j, byte_j)`. A block is solved byte-by-byte with meet-in-the-middle.
3. **Meet-in-the-middle per block.** Build a dict of the low 4 bytes' products
   (`E(4,b4)·E(5,b5)·E(6,b6)·E(7,b7)`) and scan the high 4 bytes, testing
   `need = c·(high)^−1 mod p` against it.
4. **Use the known flag shape to keep alphabets tiny.**
   - blocks 1–7: 8 lowercase-hex bytes each → 16^4 = 65,536 table entries.
   - top block: `F l a g Y {` fixed + 2 hex → 256 combos.
   - bottom block: 6 hex + `}` + `\n` → 16^3 = 4,096 table entries.
5. **Re-encrypt to confirm.** Every recovered block is checked with the public-key
   `encrypt`; the full 72-byte flag is then re-encrypted end-to-end and compared against
   the 9 published ciphertexts (`recomputed == cts → True`).

## Reproduce
```bash
cd FLAG_YARD/Incunabula
# capture the live instance (parameters are per-connection; the flag is constant)
python3 - <<'EOF'
import socket,time
s=socket.create_connection(('tcp.flagyard.com',17202),timeout=30); s.settimeout(20)
b=b''; dl=time.time()+20
while time.time()<dl:
    try: d=s.recv(65536)
    except socket.timeout: break
    if not d: break
    b+=d
    if len(b)>2000 and b.count(b']')>=2 and b.rstrip().endswith(b']'): break
open('instance.txt','wb').write(b)
EOF
# solve it (byte-level MITM with the FlagY{<64 hex>}\n structure)
python3 solve2.py instance.txt
```

## Flag
```
FlagY{aa78a3b3cfc9bf5b46b24e28d415246c984b186742bde392bd17d9ec6675d97c}
```

Verified by re-encrypting the recovered flag under the public key and matching all 9
ciphertexts exactly (independent of the byte-level solver), on the live instance
`tcp.flagyard.com:17202`.
