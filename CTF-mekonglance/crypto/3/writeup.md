# Silt Beneath The Seal ("Silt Happens")

## Category
Crypto

## Summary
The instance is a small-secret LWE problem wrapped around a modular subset-sum
"seal" and an AES-256-GCM capsule.

1. **LWE (n = 1).**  `b_i = a_i * (anchor + hidden_offset) + error_i (mod modulus)`
   with `0 <= hidden_offset < 2^44` and `|error_i| < 2^30`, over a ~245-bit
   modulus. Because the secret and errors are both tiny relative to `q`, the
   secret is recovered exactly by a CVP in a Kannan-embedding lattice
   (`fpylll`). Result: `hidden_offset = 377516666749`.
2. **Silt lock (modular subset sum).**  The seal derives 58 "stones"
   `stone_i = SHA256(min_be(hidden_parameter) || "|silt-lock-stone-v2|" || salt || u16_be(i)) mod 2^54`
   and requires a 0/1 subset summing to `target (mod 2^54)` whose little-endian
   bitmask hashes to `mask_sha256`. Density is 58/54 ≈ 1.07, the regime where a
   plain LLL/CJLOSS attack drowns in short integer relations, so it was solved
   with a Horowitz–Sahni meet-in-the-middle (2^27 stored sums, 2^31 probes) in C.
   The mask that matches `mask_sha256` is `44c188b999781c01`.
3. **Capsule.**  `key = SHA256(min_be(hidden_parameter) || "|silt-vault-v2|" || mask_bytes)`
   decrypts a GCM-sealed token.

**Critical subtlety:** both the stone derivation and the capsule KDF use the
*FULL* secret `hidden_parameter = anchor + hidden_offset`, not the bare offset.
Using only the recovered offset produces a subset-sum whose masks never match
`mask_sha256`; adding `anchor` makes `mask_sha256` match exactly, confirming the
interpretation.

The authenticated GCM decryption yields the submission token:

```
SILT-e6de17a311c45f1bd1d924d9356e2947
```

Per the instance brief the token is then submitted with `nc HOST PORT` +
`SUBMIT <token>`. No host/port is embedded in the local artifacts (the platform
supplies it), so the remote LMC{...} echo could not be produced locally; the
cryptographic recovery itself is complete and reproducible (AES-GCM tag verifies).

## Steps
1. `d_i = (b_i - a_i*anchor) mod q`; this satisfies `d_i = a_i*h + e_i (mod q)`.
2. Build the Kannan lattice with rows `[q*e_i | 0]` and `[a_0..a_{k-1} | 1]`,
   LLL-reduce, and run `CVP.closest_vector` toward `(d | 0)`. The last
   coordinate of the closest vector is `h`. Verify `|d_i - a_i*h mod q| < 2^30`
   for all 34 samples (max observed `1056002223 < 1073741824`).
3. Set `hidden_parameter P = anchor + h`.
4. Derive the 58 stones; run the C meet-in-the-middle: store all `2^27` subset
   sums of stones 0..26 in an open-addressing hash table, then scan all `2^31`
   subsets of stones 27..57 (Gray-code enumeration split into 5 prefix bits ×
   26 suffix bits, OpenMP), and for each probe `(target - s_B) mod 2^54`.
5. For every hit, rebuild the 58-bit mask (bit `i` = stone `i`, 8-byte
   little-endian bitset), hash it, and compare to `mask_sha256`.
   `44c188b999781c01` matches.
6. Derive the AES-256-GCM key from `min_be(P) || "|silt-vault-v2|" || mask`,
   decrypt `ct` with `nonce`/`aad`/`tag`; the tag verifies and the plaintext is
   `{"token":"SILT-e6de17a311c45f1bd1d924d9356e2947"}`.

## Reproduce
```bash
cd CTF-mekonglance/crypto/3
python3 -m venv .venv && . .venv/bin/activate
pip install fpylll cysignals pycryptodome
gcc -O3 -march=native -fopenmp -o mitm mitm.c
OMP_NUM_THREADS=16 python3 solve.py
```
`mitm.c` needs ~2.2 GB RAM (2^28-slot hash table) and runs in ~30 s on 16 cores.
`resolve` is deterministic; two independent runs produced the same mask/token.

## Flag
```
SILT-e6de17a311c45f1bd1d924d9356e2947   (SUBMIT token; final LMC{...} requires the remote checker)
```
