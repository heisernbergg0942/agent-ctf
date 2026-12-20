# Wrap Battle

## Category
PWN (HTTP request smuggling / BSS overflow → FSOP → RCE)

**Flag:** `LMC{content_length_lied_to_the_relay}` · **Remote:** `nc 47.131.225.172 19402`

## Summary
`wrap_battle` is a tiny HTTP/1.1 "customs relay" (PIE, NX, full RELRO, canary) with
`/append`, `/correct`, `/snapshot`, `/consume`, `/status` endpoints. The header parser
accepts `Content-Length` **and** `Transfer-Encoding: chunked` simultaneously, and the
chunked decoder copies up to `Content-Length` (max `0x1000`) bytes into a `0x100`-byte
BSS body buffer — overflowing the view table (`u32 len`, `u64 ptr`), the active flags,
the views count, and the consume stack.

Every `/append` and `/consume` ends with `call (DAT_106050 ^ secret)` where
`DAT_106050 = secret ^ 0x1249` (the logger). Two info leaks + one arbitrary write turn
this into code execution:

1. `GET /status` sends a fixed 64-byte stack buffer; bytes 56..63 are `param_1` — the
   per-process XOR secret.
2. A chunked body of exactly `0x104` bytes overwrites `view[0].len` (huge) while stopping
   short of `view[0].ptr` (still `&arena`). `GET /snapshot` clamps at `&DAT_106050` and
   leaks `arena[0..0x100F]`, including `DAT_106048 = &arena` at `arena+0x1008` → PIE.
3. A second overflow crafts a view pointing at `.got` → `GET /snapshot` leaks libc
   pointers. Fingerprint = **Debian bookworm glibc 2.36-9+deb12u14** (all offsets match).
4. Another overflow crafts 5 arbitrary-write views; `POST /correct` writes into the BSS
   arena a fake `FILE`/`_IO_wide_data`/wide-vtable and overwrites `_IO_list_all` and the
   XOR key.
5. Triggering `/append` jumps to `exit()` → `_IO_cleanup` → `_IO_flush_all_lockp` →
   `_IO_wfile_overflow` → `_IO_wdoallocbuf` → `wide_vtable.__doallocate` (offset `0x68`)
   = `system("pe;cat /run/challenge/flag")`. The fake FILE's `_flags` bytes are the first
   two letters of the command (`pe`), chosen so `_IO_NO_WRITES`/`_IO_UNBUFFERED` stay
   clear and the command string fits before `_IO_write_base` at offset `0x20`.

The container was also enumerated via the shell: `/run/challenge/flag` (38 bytes) is the
only flag file; its bytes are exactly `LMC{content_length_lied_to_the_relay}\n` (verified
with `od -c`).

## Steps
1. **Recon** — `file`/`strings` (XOR-`0x5a`-obfuscated `/run/challenge/flag`, win function
   at PIE+`0x1355`), pyghidra decompilation of all handlers; note the `/status` 64-byte
   leak and the XOR-protected logger call.
2. **Stage 1 (leak secret + PIE)** — `GET /status` → secret; append 16 bytes; chunked
   `CL=0x104` overflow → `view[0].len=0x2000`; `GET /snapshot` → `&arena` at copy offset
   `0x1008` → PIE base.
3. **Stage 2 (leak libc)** — chunked overflow crafts `view[2]={len:0x100, ptr:got}`,
   `views_count=4`; `GET /snapshot` → `__libc_start_main` at GOT `0x4fd8`; identified as
   glibc 2.36-9+deb12u14 → `libc = leak - 0x27280`.
4. **Stage 3 (FSOP)** — one overflow crafts views 2..6 (`arena` chunks, `_IO_list_all`,
   XOR key); five `POST /correct` writes build:
   - fake `FILE` at `arena` (`_flags`="pe;c", `_IO_write_base=0`, `_IO_write_ptr=1`,
     `_wide_data=arena+0x100`, `_vtable=_IO_wfile_jumps`)
   - fake wide data (`_wide_vtable=arena+0x200`)
   - fake wide vtable (`__doallocate[0x68]=system`)
   - `_IO_list_all = arena`
   - `DAT_106050 = secret ^ exit`
5. **Trigger** — `POST /append` → logger call → `exit` → flush → `system("pe;cat
   /run/challenge/flag")` → flag on the socket.

## Reproduce
```bash
# stage 1 (win() path — prints ./flag)
python3 exploit.py --host 47.131.225.172 --port 19402

# stage 2 (FSOP → system, reads /run/challenge/flag directly)
python3 exploit2.py --host 47.131.225.172 --port 19402

# local test (Deja vu binary + dummy flag; Debian 12 libc via its own loader)
mkdir -p /tmp/wraptest && cp wrap_battle /tmp/wraptest && cd /tmp/wraptest
echo -n 'LMC{local_test_flag}' > flag
./run.sh  # execs ld-linux from the Debian 12 libc package
python3 exploit2.py --local ./run.sh \
  --libc /tmp/opencode/libc/extracted/lib/x86_64-linux-gnu/libc.so.6 --cmd 'pe;cat flag'
```

Both scripts verified against the remote (multiple fresh connections, different ASLR
bases and per-process secrets), each printing:

```
[+] FLAG: LMC{content_length_lied_to_the_relay}
```

Byte-level verification on the instance:
```
$ pe;od -c /run/challenge/flag
L M C { c o n t e n t _ l e n g t h _ l i e d _ t o _ t h e _ r e l a y } \n
$ pe;find / -name flag     → /run/challenge/flag  (only flag file on the box)
```

## Flag
`LMC{content_length_lied_to_the_relay}`
