# VULN#003 — DNS response inspection service (c-ares CAA parser)

## Category
PWN / memory-safety vulnerability reproduction (OSS-Fuzz regression)

## Summary
The target is a DNS-reply inspection service at `169.58.126.107:7028` built
from the exact c-ares source tree in `src/`. The tree identifies itself as
"1.16.1", but its file hashes match commit
`89e9eeb4efbd4ad487ef9c9debbe9920e7b3b236` ("fuzz CAA parsing",
2020-09-26) — the direct parent of the fix commit
`4d6975b3ec24` ("Fix OSSFuzz reported issue in CAA reply parsing",
2020-09-28).

`src/lib/ares_parse_caa_reply.c` reads the first two RDATA bytes of a CAA
record before checking that the RDATA is long enough:

```c
caa_curr->critical = (int)*strptr++;
caa_curr->plength  = (int)*strptr++;
if (caa_curr->plength <= 0 || (int)caa_curr->plength >= rr_len - 2)
```

With `rdlength == 0` and the record ending at the end of the DNS message,
the `plength` read is one byte past the supplied buffer. Under MSan it is a
`use-of-uninitialized-value`; under ASan with an exact-size input buffer it
is a `heap-buffer-overflow READ`. This is OSS-Fuzz issue 26012
(now `issues.oss-fuzz.com/42487774`):

```
Job Type : libfuzzer_msan_c-ares
Sanitizer: memory (MSAN)
Crash    : Use-of-uninitialized-value
Crash State: ares_parse_caa_reply -> ares-test-fuzz.c
```

The fix inserted `if (rr_len < 2) { status = ARES_EBADRESP; break; }`
before the two reads (released in c-ares 1.17.0).

The service frames a DNS message as `[u32 big-endian length][message]` and
runs it through the OSS-Fuzz `ares_parse_reply_fuzzer` harness, which calls
every `ares_parse_*_reply()` function. A reproducible memory error is
reported as `status: confirmed` followed by the flag.

## Steps
1. **Fingerprint the protocol.** Send a valid A reply raw, with 2-byte,
   4-byte BE/LE prefixes and as hex. Only `[u32 BE length][DNS message]`
   is accepted; anything else returns `status: bad length`. A valid A
   reply returns `status: no effect`.
2. **Identify the exact source revision.** The tarball is a git archive
   (`GIT-INFO` present, no `configure`), CMake version says `1.16.1`, and
   every file's mtime is 2020-09-26. Comparing SHA-256 of
   `ares_parse_caa_reply.c`, `ares_parse_soa_reply.c`,
   `ares_parse_a_reply.c` and `CMakeLists.txt` against GitHub shows an
   exact match with commit `89e9eeb4`. The SOA fuzz fix (May 2020) is
   already present, so the old SOA bug is not the target.
3. **Find the delta to the next fix.** `89e9eeb4` is the parent of
   `4d6975b3`, which adds the `rr_len < 2` check to
   `ares_parse_caa_reply`. The CAA record parser was added the same day
   and OSS-Fuzz immediately found the uninitialized/OOB read.
4. **Build an exact reproducer.** Craft a DNS reply with
   `qdcount = ancount = 1`, a normal `example.com` CAA question
   (`qtype = 257`), and one answer `type = CAA`, `class = IN`,
   `rdlength = 0`, placed as the last bytes of the message. The RDATA
   therefore starts at `abuf + alen`, and the `plength` read touches
   `abuf[alen]`.
5. **Verify locally.** Build the supplied tree with
   `-fsanitize=address`, link the OSS-Fuzz `ares-test-fuzz.c` harness with
   a driver that reads the input into an exactly-sized `malloc` buffer,
   and run the 41-byte packet:
   ```
   ERROR: AddressSanitizer: heap-buffer-overflow ... READ of size 1
       #0 ares_parse_caa_reply ares_parse_caa_reply.c:140
       0 bytes after 41-byte region
   ```
   The official ClusterFuzz minimized testcase
   `clusterfuzz-testcase-minimized-ares_parse_reply_fuzzer-5149417215361024`
   (45 bytes) crashes identically.
6. **Submit to the service.** Send the framed packet. The service confirmed
   the crash and returned the flag:
   ```
   status: confirmed
   FLAG: CTF{7be3ffc6c7dd708e925627551706e233}
   ```

## Reproduce
```bash
cd BattleofAmeria/Vuln003
python3 solve.py            # defaults to 169.58.126.107:7028
```

Local sanitizer reproduction (optional; uses the supplied `src/` tree):
```bash
cmake -S src -B build -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
  -DCARES_STATIC=ON -DCARES_SHARED=OFF -DCARES_BUILD_TOOLS=OFF \
  -DCMAKE_C_FLAGS="-fsanitize=address -g -O1"
cmake --build build -j
gcc -fsanitize=address -Ibuild -Isrc/include local_fuzz_driver.c \
  build/lib/libcares.a -o /tmp/fuzzdrv
/tmp/fuzzdrv payload_caa_r0.bin   # heap-buffer-overflow in ares_parse_caa_reply
```

## Flag
`CTF{7be3ffc6c7dd708e925627551706e233}`

## Notes
- The service's status strings map to the harness state machine:
  - `bad length` — frame length does not match / length out of range;
  - `not valid` — message rejected by the DNS sanity check;
  - `rate limited` — valid submissions are rate-limited (invalid ones are
    rejected before the limiter);
  - `no effect` — all parsers ran without a sanitizer finding;
  - `confirmed` — reproducible memory error; the flag follows.
- `solve.py` retries with a long backoff if the limiter fires.
