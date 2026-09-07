# Super Quick Logic Invitational

## Category
Web (blind SQL injection)

## Summary
A Flask "logic game" where you answer 201 trivia problems against a 30-second
timer. The answer submission concatenates user input directly into a SQLite
query and, on error, leaks the full query. The `correct` boolean in the JSON
response serves as a clean blind SQLi oracle, which is used to dump the answer
to problem 201 — whose question is literally "What is the flag for this CTF
challenge?".

Two things gate the target first: the app rejects `curl`/`python-requests`
User-Agents with a 403 (a browser UA fixes it), and a correct-looking payload
like `' OR '1'='1 --` silently fails because `--` lands inside the string
literal (`'1'='1 --'` → `"1" = "1 --"` → false).

## Steps
1. GET `/` with a browser `User-Agent` (else 403).
2. GET `/game` to obtain the CSRF token; observe `/submit` (POST `answer`,
   `csrf_token`) and `/next_problem`.
3. Submit `'` → 500 error leaking:
   `SELECT * FROM problems WHERE id = X AND answer = '''`
   → SQLite, `problems` table has 4 columns.
4. Blind oracle: `answer = ' OR (<cond>) --` makes `correct` reflect `cond`.
   (Use `OR (...) --`, not `OR 'x'='y --`, because `--` inside a string is
   absorbed by the string literal.)
5. Extract `(SELECT answer FROM problems WHERE id=201)` char-by-char via
   `unicode(substr(...))` binary search; verify with a `hex()` equality check.

## Reproduce
```bash
python3 MetaCTF/SuperQuickLogicInvitational/solve.py --target http://4szo0f9w.chals.mctf.io/
```

## Flag
MetaCTF{wh4t_1s_7h3_fl4g_f0r_7hi5_ch5l1eng3}
