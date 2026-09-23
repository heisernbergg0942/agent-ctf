# RansomFlag

## Category
Crypto

## Summary
The shipped `crypto.py` bundles every parameter it needs in its header comment and applies three
layers of encryption, all of which are reversible from the published data:

1. **Layer 1** — the flag is encrypted with `ChaCha20` under a random 32-byte key; the 8-byte nonce
   and the base64 ciphertext are printed.
2. **Layer 2** — that ChaCha20 key is obfuscated by XOR with the repeating string `"0x1337"` and
   base64-encoded.
3. **Layer 3** — the base64 string is RSA-encrypted **character-wise** (`pow(ord(ch), e, n)`) under a
   deliberately tiny modulus: `n = 57833`, `e = 16031`.

The flaw is that the challenge publishes the **private** CRT-free pair `(d, n)` = `(56771, 57833)`.
Since `e*d ≡ 1 (mod φ)`, `pow(c, d, n)` inverts layer 3 directly per value — no factoring of `n` is
even required, and `n` is 16 bits anyway (`57833 = 151 * 383`), so `e` can be recovered as
`d⁻¹ mod φ` for a round-trip check. Layers 2 and 1 then invert algebraically.

## Steps
1. Parse `crypto.py` for the encrypted flag, the nonce, `d`, `n`, and the RSA value list.
2. Layer 3 inverse: `ord_i = pow(c_i, d, n)` for each published value → `base64(obfuscated_key)`.
   All 44 values are printable, and they base64-decode to exactly 32 bytes.
3. Layer 2 inverse: `key[i] = obfuscated_key[i] ^ ord("0x1337"[i % 6])`.
4. Layer 1 inverse: `ChaCha20.new(key=key, nonce=base64decode(nonce)).decrypt(base64decode(ct))`.

Recovered intermediates:
* obfuscated key `cdabcfa1a505e5ea5cb297f476efb09f69e05a84ac361ed38b04dc01586c11bb`
* ChaCha20 key `fdd3fe929632d5926d81a4c3469781ac5ad76afc9d052de4bb7ced326b5b21c3` (32 bytes)
* nonce `9c513ef637d74ca3` (8 bytes)

## Reproduce
```bash
cd "FLAG_YARD/Randsomflag"
python3 solve.py crypto.py
```

## Verification
Three independent checks, all inside `solve.py`:
| check | result |
|---|---|
| every recovered RSA plaintext is a printable base64 character, decoding to 32 bytes | True |
| re-encrypting the recovered ordinals with the recovered `e = d⁻¹ mod φ` (`e*d mod φ == 1`) reproduces the published `Encrypted Message` list exactly | True |
| re-encrypting the recovered flag with the recovered key/nonce reproduces the published `Encrypted Flag` `4HGJ/3Y6iekXR+FXdpdpa+ww4601QUtLGAzHO/8=` exactly | True |

Independently corroborated by the public mirror's `challenges/Crypto/16-ransomflag/solution.md` and
`metadata.json`, which both give the same flag.

## Flag
FlagY{Hybr!d_Encryp7i0n_Fl4g}
