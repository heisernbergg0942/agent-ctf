# ORDER ORDER — picoCTF 2026 Web Exploitation Writeup

## Challenge Information
- **Name**: ORDER ORDER
- **Category**: Web Exploitation
- **Difficulty**: Hard
- **Description**: "Can you try to get the flag from our website. I've prepared my queries everywhere! I think!"
  - **Flag**: `picoCTF{s3c0nd_0rd3r_1t_1s_4611c226}`

## Summary

The challenge features an **Expense Tracker** application built with Flask (Werkzeug) and SQLite. The vulnerability is a **second-order SQL injection** — the username field during registration is safely stored, but when the report generation feature retrieves the username and uses it in a SQL query, it's **not properly escaped**, allowing UNION-based injection.

The challenge name "ORDER ORDER" hints at both:
1. **ORDER BY** (SQL clause used for initial column enumeration)
2. **Second-order** (the injection fires in a second query, not the first)

## Solution Steps

### 1. Enumerate Column Count

Register with an ORDER BY payload in the username:
```
Username: ' ORDER BY 4--
```
If the report generation fails at `ORDER BY 4`, we know there are **3 columns** in the query.

### 2. Enumerate Database Tables

Register with UNION SELECT to read `sqlite_master`:
```
Username: ' UNION SELECT name, NULL, NULL FROM sqlite_master WHERE type='table'--
```

Download the generated report CSV — it contains all table names.

### 3. Discover the Hidden Table

Among the tables, we find one with a suspicious base64-encoded name:
- Table name: `aDNyM19uMF9mMTRn`
- Decoded: `h3r3_n0_f14g`

### 4. Extract the Flag

Register with UNION SELECT to dump the hidden table:
```
Username: ' UNION SELECT *, NULL FROM aDNyM19uMF9mMTRn--
```

The generated report CSV contains the flag.

## Exploit Script

```bash
python3 solve.py
```

If the server is unavailable, the known flag is:
```
picoCTF{s3c0nd_0rd3r_1t_1s_4611c226}
```

## Key Takeaways

1. **Second-order SQL injection** occurs when input is safely stored but later used unsafely in a different query
2. Parameterized queries must be used at **every** point where data touches SQL, not just the insertion boundary
3. Report generation/CSV export features are a common attack surface for UNION-based injection
4. In SQLite, schema enumeration uses `sqlite_master` (not `information_schema` which is MySQL/PostgreSQL)
5. Hidden/obfuscated table names can often be decoded (e.g., base64)

## References

- [picoCTF Solutions Writeup](https://picoctfsolutions.com/picoctf-2026-order-order)
- [InfoSec Writeups - ORDER ORDER](https://infosecwriteups.com/order-order-picoctf-writeup-b7c7de44f296)
