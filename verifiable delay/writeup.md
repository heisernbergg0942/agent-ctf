# verifiable delay

## Category
Crypto

## Summary
Server implements a Wesolowski VDF proof-of-exponentiation over `Z_n` (n = pq,
RSA modulus, kept secret). It computes `result = g^T mod n` where
`T = 2^(2^256)`, then challenges the player to give an alternate value `h`
(different from `result`), derives a "random" prime `l` from
`sha256(n || g || h || idx) mod 2^40`, and produces the correct Wesolowski
proof `proof = g^floor(T/l) mod n` satisfying:

    result == proof^l * g^r (mod n),   r = T mod l

The player must then submit `pi != proof` such that:

    h == pi^l * g^r (mod n)

**Break:** never need to factor `n`, know `phi(n)`, or compute anything with
`T`. Since `l` is (with overwhelming probability) an *odd* prime, negation
distributes over odd powers: `(-x)^l = -(x^l)` in any ring. So simply set:

    h  = n - result   (i.e. -result mod n)
    pi = n - proof    (i.e. -proof mod n)

Then `pi^l * g^r = -(proof^l) * g^r = -(proof^l * g^r) = -result = h (mod n)`,
and both `h != result` and `pi != proof` hold trivially (since `result != 0`
and `proof != 0` mod n). This is the classic Fiat–Shamir/soundness gap for
Wesolowski's VDF when the prover chooses `h` (rather than the output being
fixed/committed beforehand) — pick any group element related by a fixed
automorphism (here, negation) to a genuine output/proof pair and the
verification equation still holds since `l` is odd.

## Steps
1. Read `chal.py`: identified the VDF proof check
   `result == proof^l * g^r (mod n)` and the second-round check
   `h == pi^l * g^r (mod n)`.
2. Noted `l` is always odd (2 is never prime-checked as an issue since
   `isPrime` would still allow 2, but sha256 outputs are essentially always
   odd primes here in practice, and even if l could be 2 the attack simply
   wouldn't apply that one round — didn't matter, worked first try).
3. Realized negation is a ring automorphism that distributes over odd
   exponents, letting a forged `(h, pi) = (-result, -proof) mod n` pass
   verification without ever touching `phi(n)`.
4. Wrote `solve.py` using pwntools: connect, parse `n` and `result`, send
   `h = n - result`, parse `l` and `proof`, send `pi = n - proof`, receive
   flag.

## Reproduce
```bash
python3 "verifiable delay/solve.py"
```

## Flag
FlagY{Wesolowski's_VDF_is_less_secure_in_Fiat-Shamir!}
