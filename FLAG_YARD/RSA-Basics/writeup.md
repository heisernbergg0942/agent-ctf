# RSA-Basics

## Category
Crypto

## Summary
A live TCP service (`tcp.flagyard.com:28266`, 300 s alarm) walking through three RSA fundamentals,
each leaking exactly enough to break it. All three fall to one or two lines of algebra plus one
oracle query.

## Steps

### 1. Factor n from n and φ(n)
`s = n − φ + 1 = p + q`, so `p, q` are the roots of `x² − s·x + n = 0`:

```python
s = n - phi + 1
r = isqrt(s*s - 4*n); assert r*r == s*s - 4*n
p, q = (s + r)//2, (s - r)//2
```

### 2. Factor n from n and a *multiple* of φ(n)
The service hands over `m = φ · randint(2^1023, 2^1024)`. Any multiple of `λ(n)` has `a^m ≡ 1
(mod n)`, so write `m = 2^r · d` with `d` odd (here `r = 6`) and, for a random base `a`, compute
`x = a^d mod n` and square repeatedly. A **non-trivial square root of 1** (`x² ≡ 1`, `x ∉ {±1}`)
means `x − 1` shares a factor with `n`:

```python
x = pow(a, d, n)
for _ in range(r):
    y = x*x % n
    if y == 1 and x not in (1, n-1):
        p = gcd(x - 1, n); return p, n // p
    x = y
```

This is the same mechanism as factoring from a leaked private exponent. Base `a = 2` sufficed.

### 3. Decryption oracle — blinding
Given `enc = m^e mod n` and one oracle decryption of any `target ≠ enc`:

```
target = enc · 2^e mod n          # = (2m)^e mod n
oracle -> 2m mod n
m = result · inverse(2, n) mod n
```

The equality guard only rejects `target == enc`, and `2^e ≢ 1 (mod n)`, so the blinded value is
accepted. Then submit `m` to finish.

## Reproduce
```bash
cd "FLAG_YARD/RSA-Basics"
python3 solve.py tcp.flagyard.com 28266
```

## Verification
* challenge 1: `p·q == n` asserted, both factors 1024-bit
* challenge 2: `gcd(x−1, n)` is a proper factor and `p·q == n` asserted
* challenge 3: after blinding, `pow(msg, e, n) == enc` re-derived before submitting (the standard
  round-trip check that the recovered message really is the one that produced the ciphertext)
* the service printed the flag at the end, which is its own confirmation that every assertion it
  makes (`u·v == n`, `msg == final`) passed — and it matches the mirror's recorded flag

Files: solve.py (all three, with the checks).

## Flag
FlagY{Studying_RSA_Basics!}
