# Twin Polaroids

## Category

Crypto

## Summary

The challenge combines RSA and AES-CTR. The intended Sage solver recovers the
RSA prime from a leaked high half using Coppersmith, decrypts the AES key, and
then decrypts the image payload. The decrypted tail contains three low-exponent
RSA ciphertexts; Hastad CRT plus an integer cube root recovers the flag.

## Reproduce

Run the Sage solver from the challenge directory:

```bash
sage Crypto/TwinPolaroids/solve.sage
```

The stored solved artifact is:

```bash
cat Crypto/TwinPolaroids/dist/flag.txt
```

## Flag

```text
MPTC{c0pp3rSm1th_m33ts_h4St4d_4t_4ngk0r_W4t}
```
