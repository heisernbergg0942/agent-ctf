# Brand Kit

## Category
Web

## Summary
The logo upload's **extension validation reads the wrong dot-separated segment**.
It treats the *second* segment as the extension (so `logo.png.php` → `png`), while
the stored filename keeps its trailing `.php`. Because nginx routes any `*.php`
URI to PHP-FPM, uploading a **PNG-magic-bytes + PHP-code polyglot** passes the
`finfo` content check (which only inspects the leading magic bytes) and then gets
executed as PHP when the stored URL is requested. `disable_functions` blocks
shell primitives (`system`, `exec`, …) but not `glob()` / `readfile()`, so we can
list `/` to learn the random flag filename and then read it.

## Steps
1. Upload a file whose bytes start with the 8-byte PNG signature
   `89 50 4E 47 0D 0A 1A 0A` followed by `<?php ... ?>`, named `logo.png.php`
   (extension check sees `png` = allowed; file still ends in `.php`).
   - Extension whitelist is evaluated on the **2nd** dot segment: `x.php` →
     rejected, `logo.php.png` → rejected, `logo.png.php` → accepted.
2. The first polyglot body runs `glob('/*')` to enumerate `/`, revealing the flag
   file (e.g. `/flag-33ebe70a06a4017da2c4a910cf2aa95f.txt`).
3. Upload a second polyglot whose body runs `readfile('/flag-<random>.txt')`.
4. Request the stored URL; strip the echoed PNG header bytes and read the flag.

## Reproduce
```bash
python3 MetaCTF/BrandKit/solve.py
```

## Flag
MetaCTF{ju5t_a_b17_0f_f1l3_3x3cut10n_a5_a_tr3at}
