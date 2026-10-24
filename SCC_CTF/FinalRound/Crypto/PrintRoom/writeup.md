# The Print Room

## Category
Crypto — Advanced+

## Summary
The server composes the attacker-controlled cover note and the secret clearance
into one phrase-coded document. Its `phrase_economised` statistic is the length
of the longest repeated phrase. By making the note start with the known document
label `CLEARANCE=` followed by a guessed flag prefix, the statistic increases by
one exactly when the next guessed character matches the hidden clearance. This
is a direct compression-length oracle in the CRIME/BREACH family.

## Steps
1. `POST /press/proof` with `{"note":"hello"}` returns a template ending in
   `NOTE=hello CLEARANCE=XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX`. The redaction is
   length-preserving and shows that the clearance is 31 characters long.
2. `POST /press/spool` with `CLEARANCE=flag{` reports
   `phrase_economised: 15`, exactly the length of that string. The hidden
   document contains the same label followed by the real flag.
3. For each next character, submit `CLEARANCE=<known-prefix><candidate>`.
   A wrong character leaves the statistic at the previous prefix length; the
   correct character raises it by one.
4. Repeating this comparison recovers
   `flag{3c0n0m1s3d_pr0_53672efe2a}`. The closing brace arrives at total flag
   length 31, matching the proof-sheet redaction.
5. `POST /press/confirm` with the recovered value returns
   `{"confirmed":true,"clearance":"flag{3c0n0m1s3d_pr0_53672efe2a}"}`.

## Reproduce
```bash
python3 SCC_CTF/FinalRound/Crypto/PrintRoom/solve.py \
  http://ec2-34-220-238-160.us-west-2.compute.amazonaws.com:8094
```

The service resets connections under heavier concurrency, so the solver uses
four workers and retries transient transport failures.

## Flag
`flag{3c0n0m1s3d_pr0_53672efe2a}`
