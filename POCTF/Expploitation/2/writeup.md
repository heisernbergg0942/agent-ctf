# Read Me My Fortune

## Category
Exploitation

## Summary

The user-controlled template is passed directly to Python `str.format`, while
the `elara` placeholder is a function object. Format-field attribute traversal
reaches that function's `__globals__` dictionary, where the module-global
`FLAG` is stored after token validation.

## Steps

1. Identify the function object supplied as `elara` to `template.format()`.
2. Use a format-field attribute walk to access its globals dictionary.
3. Read its `FLAG` entry with `{elara.__globals__[FLAG]}`.

## Reproduce

```bash
python3 Exploit.py --local
POCTF_SESSION_TOKEN='<fresh token>' python3 Exploit.py
```

## Flag

POCTF{127.1486.JJ2USIM35JPXPL5W.K5BCWJXBVOPYVY7EDGAQJ3RR4G}
