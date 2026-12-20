# Roman

## Category
Crypto — Caesar cipher

## Summary
The ciphertext is decoded word by word with Caesar shifts based on shirt numbers. The effective reverse shifts are 7, 9, 11, and 17, producing the coherent flag phrase `good_job_son`. Reapplying the forward shifts reproduces the supplied ciphertext exactly.

## Steps
1. Subtract 7 from `UCY` to obtain the known wrapper `NVR`.
2. Subtract 9 from `pxxm` to obtain `good`.
3. Subtract 11 from `uzm` to obtain `job`.
4. Subtract 17 from `jfe` to obtain `son`.
5. Join the plaintext words with the original braces and underscores, then verify every forward shift against the input.

## Reproduce
From the repository root:

```bash
python3 -m py_compile FinalRound/Crypto/Roman/solve.py
python3 FinalRound/Crypto/Roman/solve.py
```

Fresh output:

```text
[+] Word shifts: (7, 9, 11, 17)
[+] FLAG: NVR{good_job_son}
```

## Flag
NVR{good_job_son}
