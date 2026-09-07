# Stonks

- Category: Reverse Engineering
- Difficulty: medium
- Author: (challenge author not listed)
- Binary: `portfolio`

## Summary

`portfolio` is a stripped ELF that prompts for a 30-byte "trade sequence", runs it through a small Feistel-style block cipher, and compares the result against an embedded 30-byte target. Reversing the round function and inverting the 8 rounds recovers the required input, which is the flag.

## Triage

```bash
file ./portfolio
strings ./portfolio | grep -i -E 'stonk|flag|moon'
```

The binary is statically linked/stripped. Close inspection of the verifier shows:

- Input must be exactly 30 bytes.
- The input is split into a 15-byte left half and a 15-byte right half.
- 8 Feistel rounds are applied.
- The round function `F(R, K)` is:
  1. Substitute each byte of `R` through a 256-byte S-box.
  2. Forward cumulative addition modulo 256.
  3. Backward cumulative addition modulo 256.
  4. XOR the result with the 15-byte round key.
- After the final round the halves are concatenated and compared to an embedded 30-byte target.

All operations are byte-wise and reversible, so the target can be decrypted directly.

## Solve

```bash
python3 solve.py ./portfolio
```

Output:

```text
[+] FLAG: MPTC{d1am0nd_h4nds_2_th3_m00n}
```

Validation against the original binary:

```bash
printf 'MPTC{d1am0nd_h4nds_2_th3_m00n}\n' | ./portfolio
```

The program prints the success message `STONKS. to the moon. she really went up.`, confirming the recovered flag matches the embedded target.

## Flag

```text
MPTC{d1am0nd_h4nds_2_th3_m00n}
```
