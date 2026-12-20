#!/usr/bin/env python3
"""
LMC 2026 - Crypto M2 "INDEFRAUD / Nothing to declare"

The customs office gives us POST /quote, which returns
    base64( IV || AES-CBC-PKCS7( zlib.compress( record ) ) )
where `record` embeds the 40-hex-char *dispatch phrase* (the secret that keys the
AES-GCM archive `records.bin`).  The plaintext of the CBC blob is therefore
compressed together with the secret, which is a textbook CRIME/HEIST
compression oracle: a declaration that matches a prefix of the secret shrinks
the compressed stream, and although CBC padding quantises the observed length
to 16-byte buckets, averaging the bucket index over many randomised declarations
recovers the secret one nibble at a time.

`record()` (see office.py):
    b'MEKONG CUSTOMS OFFICE\nDispatch-Phrase: ' + secret
    + b'\nCargo declaration:\n' + declaration
    + b'\nBallast:' + BALLAST[:ballast]

The delimiters are newlines, which the declaration validation forbids
(printable ASCII 32..126), so a guessed prefix can only extend the match by the
newly guessed characters.  Each step therefore leaks ~0.7 bytes; batching up to
64 declarations per request and averaging over ~180 random fillers (random
printable text + random ballast length) makes the quantised bucket index
reliably rank the true nibble first.

Once the phrase is recovered, decrypt records.bin (AES-GCM,
key = SHA256(b"LMC/cargo/v1\0" + instance_id + b"\0" + phrase),
AD = instance_id), read the serial/stamp from the ZIP, and POST /submit.
"""

import argparse
import base64
import hashlib
import io
import json
import os
import random
import sys
import time
import urllib.error
import urllib.request
import zipfile

HEX = "0123456789abcdef"
PRINT = "".join(chr(c) for c in range(32, 127))
LAB = "Dispatch-Phrase: "
BATCH = 64  # server maximum items per /quote request

DEFAULT_URL = "http://47.131.225.172:15552"
HERE = os.path.dirname(os.path.abspath(__file__))


# --------------------------------------------------------------------------- #
# HTTP
# --------------------------------------------------------------------------- #
def post_json(url_path, obj, timeout=60):
    payload = json.dumps(obj).encode()
    req = urllib.request.Request(
        url_path, data=payload, headers={"Content-Type": "application/json"}
    )
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode())


def quote_chunk(url, items, tries=6):
    """items: list of {'declaration': str, 'ballast': int}. Returns list of bucket q."""
    last = None
    for attempt in range(tries):
        try:
            r = post_json(url + "/quote", {"items": items})
            out = []
            for it in r["items"]:
                n = len(base64.b64decode(it["ciphertext"]))
                # N = 16 + 16*ceil((L+1)/16)  ->  floor(L/16) = N/16 - 2
                out.append(n // 16 - 2)
            if len(out) != len(items):
                raise RuntimeError("batch length mismatch")
            return out
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(min(8.0, 0.5 * (2**attempt)))
    raise RuntimeError("quote failed: %r" % (last,))


# --------------------------------------------------------------------------- #
# Compression-oracle recovery
# --------------------------------------------------------------------------- #
def new_filler(room, rng, lo=10, hi_cap=100):
    """Random printable filler; keep declaration length <= 128."""
    hi = max(lo, min(hi_cap, room))
    ln = rng.randint(lo, hi)
    return "".join(rng.choice(PRINT) for _ in range(ln))


def recover_one_position(measure, known_prefix, i, direction, args, rng):
    """
    direction 'fwd': declaration = LAB + prefix + cand + X
    direction 'rev': declaration = cand + known_suffix + X
    Returns (best, sums, n_trials).
    """
    if direction == "fwd":
        fixed = LAB + known_prefix
        mk = lambda cand, X: fixed + cand + X
        room = 128 - (len(LAB) + len(known_prefix) + 1)
    else:
        known_suffix = known_prefix  # for reverse, this is secret[i+1:]
        mk = lambda cand, X: cand + known_suffix + X
        room = 128 - (1 + len(known_suffix))

    sums = {c: 0 for c in HEX}
    n = 0
    order = list(HEX)
    while True:
        # ---- build a batch of up to BATCH items = BATCH//16 trials ----
        items = []
        trials = 0
        while len(items) + 16 <= BATCH:
            X = new_filler(room, rng)
            b = rng.randrange(32)
            for c in HEX:
                items.append({"declaration": mk(c, X), "ballast": b})
            trials += 1
        qs = measure(items)
        for t in range(trials):
            base = t * 16
            for j, c in enumerate(HEX):
                sums[c] += qs[base + j]
        n += trials

        order = sorted(HEX, key=lambda c: sums[c])
        gap = sums[order[1]] - sums[order[0]]
        if n >= args.nmin and gap >= args.gap:
            break
        if n >= args.nmax:
            break
    return order[0], sums, n


def recover(url, start_prefix, start_index, end_index, direction, args, state_path):
    secret = start_prefix
    rng = random.Random(args.seed + (0 if direction == "fwd" else 1000))

    def measure(items):
        return quote_chunk(url, items)

    step = 1 if direction == "fwd" else -1
    for i in range(start_index, end_index, step):
        if direction == "fwd":
            known = secret
        else:
            # secret currently holds the known suffix S[i+1:]
            known = secret
        t0 = time.time()
        best, sums, n = recover_one_position(measure, known, i, direction, args, rng)
        dt = time.time() - t0
        if direction == "fwd":
            secret = secret + best
        else:
            secret = best + secret
        gap = sums[sorted(HEX, key=lambda c: sums[c])[1]] - sums[sorted(HEX, key=lambda c: sums[c])[0]]
        top = sorted(HEX, key=lambda c: sums[c])[:4]
        print(
            "[%s] pos %2d -> %s   n=%3d gap=%d  top=%s  (%.1fs)"
            % (direction, i, best, n, gap, ",".join(top), dt),
            flush=True,
        )
        with open(state_path, "w") as f:
            json.dump(
                {
                    "direction": direction,
                    "index": i,
                    "secret": secret if direction == "fwd" else None,
                    "suffix": secret if direction == "rev" else None,
                    "sums": sums,
                    "n": n,
                },
                f,
            )
    return secret


# --------------------------------------------------------------------------- #
# Archive decryption / submission
# --------------------------------------------------------------------------- #
def derive_key(instance_id, phrase):
    return hashlib.sha256(
        b"LMC/cargo/v1\0" + instance_id.encode() + b"\0" + phrase.encode()
    ).digest()


def try_phrase(instance_id, phrase, blob):
    try:
        from Crypto.Cipher import AES
    except ImportError:  # pragma: no cover
        raise SystemExit("pycryptodome required: pip install pycryptodome")
    if blob[:4] != b"LMC1":
        raise SystemExit("unexpected archive magic %r" % (blob[:4],))
    nonce, tag, ct = blob[4:16], blob[16:32], blob[32:]
    key = derive_key(instance_id, phrase)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    cipher.update(instance_id.encode())
    try:
        return cipher.decrypt_and_verify(ct, tag)
    except ValueError:
        return None


def submit(url, instance_id, cargo_id, serial, stamp):
    body = {
        "instance_id": instance_id,
        "cargo_id": cargo_id,
        "serial": serial,
        "stamp": stamp,
    }
    try:
        return post_json(url + "/submit", body)
    except urllib.error.HTTPError as e:
        return {"error": e.read().decode(errors="replace")}


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def ensure_evidence(url):
    ev = os.path.join(HERE, "server_evidence")
    os.makedirs(ev, exist_ok=True)
    zpath = os.path.join(ev, "evidence.zip")
    if not os.path.exists(zpath):
        data = urllib.request.urlopen(url + "/evidence", timeout=60).read()
        with open(zpath, "wb") as f:
            f.write(data)
    with zipfile.ZipFile(zpath) as z:
        z.extractall(ev)
    with open(os.path.join(ev, "dispatch.json")) as f:
        disp = json.load(f)
    with open(os.path.join(ev, "records.bin"), "rb") as f:
        blob = f.read()
    return disp, blob


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=DEFAULT_URL)
    ap.add_argument("--mode", choices=["fwd", "rev", "both"], default="fwd")
    ap.add_argument("--nmin", type=int, default=150)
    ap.add_argument("--nmax", type=int, default=360)
    ap.add_argument("--gap", type=int, default=2, help="min count gap between best and 2nd")
    ap.add_argument("--seed", type=int, default=int(time.time()))
    ap.add_argument("--phrase", default=None, help="test an existing phrase")
    args = ap.parse_args()

    print("[*] target:", args.url)
    disp, blob = ensure_evidence(args.url)
    iid = disp["instance_id"]
    cid = disp["cargo_id"]
    print("[*] instance_id:", iid)
    print("[*] cargo_id   :", cid)
    print("[*] archive    :", len(blob), "bytes")

    if args.phrase:
        phrases = [args.phrase]
    else:
        phrases = []
        fwd = rev = None
        if args.mode in ("fwd", "both"):
            fwd = recover(
                args.url,
                "",
                0,
                40,
                "fwd",
                args,
                os.path.join(HERE, "state_fwd_%d.json" % args.seed),
            )
            print("[*] forward phrase:", fwd)
            phrases.append(fwd)
        if args.mode in ("rev", "both"):
            rev = recover(
                args.url,
                "",
                37,
                -1,
                "rev",
                args,
                os.path.join(HERE, "state_rev_%d.json" % args.seed),
            )
            print("[*] reverse phrase:", rev)
            if rev:
                # reverse phrase covers positions 0..37 (plus it was built from
                # 37 downwards); positions 38,39 are unknown -> fill later.
                phrases.append(rev)
        # combined candidates
        if fwd and rev:
            # common prefix / suffix heuristics
            gap_positions = [i for i in range(40) if i < len(rev) and fwd[i] != rev[i]]
            print("[*] fwd/rev disagreements:", gap_positions)
            if not gap_positions:
                print("[*] fwd and rev agree completely")
            # brute-force the forward's unknown 38,39 for rev
            for a in HEX:
                for b in HEX:
                    phrases.append(rev[:38] + a + b)
            # mixed: take fwd up to first disagreement, rev after
            if gap_positions:
                k = gap_positions[0]
                for a in HEX:
                    for b in HEX:
                        phrases.append(fwd[:k] + a + b + rev[k + 2 :] if k + 2 <= 40 else fwd)

    # de-duplicate, test GCM
    seen = set()
    pt = None
    used = None
    for p in phrases:
        if not p or len(p) != 40 or p in seen:
            continue
        seen.add(p)
        data = try_phrase(iid, p, blob)
        if data is not None:
            pt, used = data, p
            break
    if pt is None:
        print("[-] no phrase decrypted the archive yet")
        sys.exit(2)

    print("[+] dispatch phrase:", used)
    outdir = os.path.join(HERE, "extracted", "archive")
    os.makedirs(outdir, exist_ok=True)
    zpath = os.path.join(outdir, "records.zip")
    with open(zpath, "wb") as f:
        f.write(pt)
    with zipfile.ZipFile(io.BytesIO(pt)) as z:
        print("[+] archive contents:", z.namelist())
        z.extractall(outdir)
        files = {n: z.read(n) for n in z.namelist()}
    for n, d in files.items():
        print("[*]", n, len(d))
        try:
            print(d.decode())
        except UnicodeDecodeError:
            pass

    # find serial / stamp
    serial = stamp = None
    for n, d in files.items():
        try:
            obj = json.loads(d.decode())
        except Exception:  # noqa: BLE001
            continue
        if isinstance(obj, dict):
            for key in ("serial", "cargo_serial", "serial_number"):
                if key in obj:
                    serial = str(obj[key])
            for key in ("stamp", "cargo_stamp", "seal"):
                if key in obj:
                    stamp = str(obj[key])
    print("[*] serial:", serial, "stamp:", stamp)
    if serial is None or stamp is None:
        print("[-] could not locate serial/stamp in archive")
        sys.exit(3)
    resp = submit(args.url, iid, cid, serial, stamp)
    print("[*] submit response:", resp)
    flag = resp.get("flag") if isinstance(resp, dict) else None
    if flag:
        print("[+] FLAG: %s" % flag)
    else:
        print("[-] no flag in response")
        sys.exit(4)


if __name__ == "__main__":
    main()
