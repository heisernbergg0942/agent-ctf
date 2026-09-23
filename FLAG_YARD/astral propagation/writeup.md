# astral propagation

## Category
Crypto

## Status
**SOLVED against the live instance.** The forge was run against `tcp.flagyard.com:14163`
(`protocol: tcp`, labId 4, challenge `277d169f-16cb-48e1-872d-13571623b73d`, internalPort 5000)
with **12,334 pipelined oracle queries in ~40 seconds**, and the service printed the flag. The
earlier local run against the unmodified shipped `server.py` (dummy fixture flag) is kept below as
the reproducible proof of the forgery.

## Summary
The service implements PCBC with the IV transmitted as the first block:

```
P1 = IV ^ D(C1)          C1 = E(IV ^ P1)          # encrypt
P2 = P1 ^ C1 ^ D(C2)     C2 = E(P1 ^ C1 ^ P2)
P3 = P2 ^ C2 ^ D(C3)     ...
```

and it only **decrypts**: it prints the flag iff the decrypted-and-unpadded message equals the
known constant `b'propagating cipher block chaining'`. There is no encryption oracle and no key
material — so the task is to **forge** a ciphertext.

Two facts break it:

1. **A padding oracle.** `unpad(out, 16)` is applied to the whole plaintext, and the three
   responses distinguish states cleanly: `failed to decrypt` = bad padding, `incorrect message`
   = valid padding with the wrong message, flag = valid padding *and* the exact message.
2. **The chaining is affine.** Each `Pi` is a XOR of previously-known ciphertext blocks and
   `D(Ci)`. So once `D(·)` is known at chosen points, the mode is *invertible* and a ciphertext
   can be built to decrypt to anything.

## Steps
1. **Recover `D(X)` for chosen blocks.** Send the two-block ciphertext `IV' || X`: then the whole
   plaintext is the single block `P1 = IV' ^ D(X)`, and `unpad(P1)` validates it, so `D(X)` falls
   out byte by byte (last byte first, forcing the known suffix with `IV'[j] = D(X)[j] ^ padval`).
   A candidate is confirmed by flipping `IV'[pos-1]`: the true candidate (padding exactly
   `padval`, spanning `pos..15`) survives, whereas a longer padding breaks.
2. **Build the attacker's `D` oracle into a `D` table** at the three points needed:
   ```
   A = MESSAGE[0:16]  B = MESSAGE[16:32]  G = MESSAGE[32:] + PKCS#7   (G = b'g' + 15*0x0f)
   choose C3 freely   -> learn D(C3) -> C2 = D(C3) ^ G ^ B
   learn D(C2)        ->              C1 = D(C2) ^ A ^ B
   learn D(C1)        ->              IV = A ^ D(C1)
   ```
3. **Send `IV || C1 || C2 || C3`** and read the flag.

Check of the algebra: `P1 = IV ^ D(C1) = A`; `P2 = P1 ^ C1 ^ D(C2) = B`;
`P3 = P2 ^ C2 ^ D(C3) = G` — exactly the padded `MESSAGE`.

## Reproduce
```bash
cd "FLAG_YARD/astral propagation"
python3 solve.py --local            # proves the forgery against the shipped server + dummy flag
python3 solve.py <host> <port>      # live instance
```

Local proof (unmodified `server.py`, dummy `flag.txt`):
```
[*] target blocks: A=b'propagating ciph' B=b'er block chainin' G=b'g\x0f\x0f...\x0f'
[*] recovered D(C3) using 2140 queries
[*] recovered D(C2) using 4887 queries total
[*] recovered D(C1) using 7756 queries total
[*] forged ciphertext (64 bytes): d283939f...00000000000000000000000000000000
[*] predicted plaintext blocks: b'propagating ciph' b'er block chainin' b'g\x0f\x0f...\x0f'
[*] total queries: 7757
[+] server response: flag:<dummy local test flag>
```

## Notes
* Total cost ≈ 7.8k queries, well within the service's unlimited loop.
* The answer to the challenge's question: PCBC *is* forgeable under a padding oracle. The
  propagation does not protect it, because every chaining step is a XOR — an affine function of
  the ciphertext and of `D(·)`. The oracle supplies `D(·)` at chosen points, and the linear
  structure then lets the attacker solve for a ciphertext whose plaintext is chosen.
* `C3` was taken as all zeros; any value works, since `C2` and `C1` are derived to fit.

* Live run against `tcp.flagyard.com:14163` (`solve_pipelined.py`):
```
[*] D(C3) recovered (4111 queries)
[*] D(C2) recovered (8222 queries)
[*] D(C1) recovered (12333 queries)
[*] forged ciphertext (64 bytes): 9c7e5ffb9000f4faaaa92fdb74e86e12e745cc41952af6e9da6b477a4fd2d383123b99526ddbd4533404caf295f68d4800000000000000000000000000000000
[*] plaintext check: b'propagating ciph' b'er block chainin' b'g\x0f\x0f\x0f\x0f\x0f\x0f\x0f\x0f\x0f\x0f\x0f\x0f\x0f\x0f\x0f'
[*] total queries: 12334
[+] server response: FlagY{2f6170573b1a7f8c66a650e0f6314587}
```
* **Pipelining is what made this practical.** The service answers one line per ciphertext, so
  there is no need to wait a round trip per query: send a batch and read the responses in order.
  Measured: ~4 queries/sec sequential (0.25 s per round trip) versus **~306 queries/sec pipelined**
  -- the full attack went from an estimated 30+ minutes to ~40 seconds. `solve.py` (sequential) is
  the readable reference implementation; `solve_pipelined.py` is the one to use remotely.
* The service recycles connections after roughly 12k queries; the oracle is stateless, so the
  client reconnects and re-sends the batch (implemented as a retry in `solve_pipelined.py`).
* Opening many connections at once fails (the service caps concurrency, and 48 sockets produced
  drops/hangs) -- pipelining on one connection is both faster and more reliable.

## Flag
FlagY{2f6170573b1a7f8c66a650e0f6314587}
