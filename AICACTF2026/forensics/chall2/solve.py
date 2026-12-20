#!/usr/bin/env python3
"""
stolen-session  (AICACTF 2026, forensics, by T0x1cG)

Full solve / reproduction:

  Stage 1 (pcap forensics)
    * attacker exploits BeyondTrust-style appliance (CVE-2026-1731) through the
      WebSocket "remoteVersion" bash-arithmetic command injection
    * appliance downloads a Python C2 implant (BEAR-C2) over HTTPS 8443
    * the HTTPS listener uses a 2048-bit RSA cert whose two primes are almost
      equal -> Fermat factorisation recovers the private key
    * decrypt every TLS session (RSA key exchange) -> recover the implant, its
      AES-128-CBC key, the /news task pages and /news/comment results

  Stage 2 (incident desk)
    * answer the 10 questions at the remote incident desk

Usage:
    python3 solve.py [--pcap PATH] [--skip-desk]
Prints: [+] FLAG: AICA{...}
"""
import argparse, base64, gzip, hashlib, hmac, io, json, os, re, ssl
import subprocess, sys, urllib.parse, urllib.request, zlib

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- pcap locate
def ensure_pcap(pcap):
    if pcap and os.path.isfile(pcap):
        return pcap
    ev = os.path.join(HERE, "extracted", "evidence", "rs_dmz.pcap")
    if os.path.isfile(ev):
        return ev
    z = os.path.join(HERE, "stolen-session.7z")
    if os.path.isfile(z):
        subprocess.run(["7z", "x", z, "-o" + os.path.join(HERE, "extracted"), "-y"],
                       check=True, stdout=subprocess.DEVNULL)
        return ev
    sys.exit("pcap not found (pass --pcap)")

# ------------------------------------------------------- RSA / TLS recovery
def rsa_from_cert(pcap, workdir):
    """Extract server cert modulus from the pcap and factor it with Fermat."""
    cmd = ["tshark", "-r", pcap, "-Y", "tls.handshake.type==11",
           "-T", "fields", "-e", "tls.handshake.certificate"]
    der_hex = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL).split("\n")[0].strip()
    der = bytes.fromhex(der_hex)
    der_path = os.path.join(workdir, "cert.der")
    open(der_path, "wb").write(der)
    mod = subprocess.check_output(["openssl", "x509", "-inform", "DER", "-in", der_path,
                                   "-noout", "-modulus"], text=True)
    n = int(re.search(r"Modulus=([0-9A-Fa-f]+)", mod).group(1), 16)
    e = 65537
    a = __import__("math").isqrt(n)
    if a * a < n:
        a += 1
    for _ in range(10_000_000):
        b2 = a * a - n
        b = __import__("math").isqrt(b2)
        if b * b == b2:
            p, q = a - b, a + b
            break
        a += 1
    else:
        sys.exit("Fermat factorisation failed")
    assert p * q == n
    d = pow(e, -1, (p - 1) * (q - 1))
    return {"n": n, "e": e, "d": d, "p": p, "q": q}

def _p_hash(secret, seed, size, algo):
    out, a = b"", seed
    while len(out) < size:
        a = hmac.new(secret, a, algo).digest()
        out += hmac.new(secret, a + seed, algo).digest()
    return out[:size]

def _prf(secret, label, seed, size, algo):
    return _p_hash(secret, label + seed, size, algo)

def _records(buf):
    r, i = [], 0
    while i + 5 <= len(buf):
        ct, ln = buf[i], int.from_bytes(buf[i+3:i+5], "big")
        if i + 5 + ln > len(buf):
            break
        r.append((ct, buf[i+5:i+5+ln]))
        i += 5 + ln
    return r

def _hs(records):
    out = []
    for ct, pl in records:
        if ct != 22:
            continue
        j = 0
        while j + 4 <= len(pl):
            ln = int.from_bytes(pl[j+1:j+4], "big")
            if j + 4 + ln > len(pl):
                break
            out.append((pl[j], pl[j:j+4+ln], pl[j+4:j+4+ln]))
            j += 4 + ln
    return out

def build_keylog(pcap, rsa, workdir):
    """Recompute TLS master secrets (RSA kex + extended master secret) -> keylog."""
    from cryptography.hazmat.primitives.asymmetric import rsa as _r
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import padding
    from scapy.all import rdpcap, IP, TCP

    n, e, d = rsa["n"], rsa["e"], rsa["d"]
    priv = _r.RSAPrivateNumbers(
        p=rsa["p"], q=rsa["q"], d=d, dmp1=d % (rsa["p"]-1), dmq1=d % (rsa["q"]-1),
        iqmp=pow(rsa["q"], -1, rsa["p"]),
        public_numbers=_r.RSAPublicNumbers(e, n),
    ).private_key()
    open(os.path.join(workdir, "server.key"), "wb").write(priv.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL,
        serialization.NoEncryption()))

    segs = {}
    for p in rdpcap(pcap):
        if not (p.haslayer(IP) and p.haslayer(TCP)):
            continue
        ip, tcp = p[IP], p[TCP]
        if 8443 not in (tcp.sport, tcp.dport) or len(tcp.payload) == 0:
            continue
        sid = tuple(sorted([(ip.src, tcp.sport), (ip.dst, tcp.dport)]))
        segs.setdefault(sid, []).append((ip.src, tcp.sport, int(tcp.seq), bytes(tcp.payload)))

    def assemble(parts):
        parts.sort()
        base = parts[0][0]
        buf = b""
        for seq, data in parts:
            off = seq - base
            if off > len(buf):
                buf += b"\x00" * (off - len(buf))
            buf = buf[:off] + data + buf[off+len(data):]
        return buf

    lines = []
    for sid, items in segs.items():
        dirs = {}
        for src, sport, seq, data in items:
            dirs.setdefault((src, sport), []).append((seq, data))
        recon = {k: assemble(v) for k, v in dirs.items()}
        client_k = None
        for k, buf in recon.items():
            recs = _records(buf)
            if any(ct == 22 and pl[:1] == b"\x01" for ct, pl in recs):
                client_k = k
                break
        if not client_k:
            continue
        server_k = [k for k in recon if k != client_k][0]
        ch = _hs(_records(recon[client_k]))
        sh = _hs(_records(recon[server_k]))
        ch_body = ch[0][2]
        client_random = ch_body[2:34]
        sh_body = next(b for t, r, b in sh if t == 2)
        server_random = sh_body[2:34]
        cke = next((b for t, r, b in ch if t == 16), None)
        if cke is None:
            continue
        enc = cke[2:2+int.from_bytes(cke[0:2], "big")]
        pms = priv.decrypt(enc, padding.PKCS1v15())
        transcript = b""
        transcript += next(r for t, r, b in ch if t == 1)
        transcript += next(r for t, r, b in sh if t == 2)
        for t in (11, 14):
            transcript += b"".join(r for tt, r, b in sh if tt == t)
        transcript += next(r for t, r, b in ch if t == 16)
        sha = hashlib.sha256
        master = _prf(pms, b"extended master secret", sha(transcript).digest(), 48, sha)
        lines.append("CLIENT_RANDOM %s %s" % (client_random.hex(), master.hex()))

    kl = os.path.join(workdir, "keys.log")
    open(kl, "w").write("\n".join(lines) + "\n")
    return kl

# ------------------------------------------------------- decode BEAR-C2
def decode_implant(src):
    """Unwrap the nested base64+zlib layers of update.py -> plaintext implant."""
    code = src
    for _ in range(40):
        m = re.search(r"base64\.b64decode\('([^']+)'\)", code)
        if not m:
            return code
        code = zlib.decompress(base64.b64decode(m.group(1))).decode("utf-8", "replace")
    return code

def unseal(key_hex, s):
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import unpad
    raw = base64.b64decode(s)
    return unpad(AES.new(bytes.fromhex(key_hex), AES.MODE_CBC, raw[:16]).decrypt(raw[16:]), 16)

# ------------------------------------------------------- incident desk
BASE = "https://stolen-session-2be3832c5a5f.35-240-188-210.sslip.io"
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

def _req(path, obj=None):
    if obj is None:
        r = urllib.request.Request(BASE + path)
    else:
        r = urllib.request.Request(BASE + path, data=json.dumps(obj).encode(),
                                   headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(r, context=CTX, timeout=30) as resp:
        return json.loads(resp.read().decode())

def run_desk(answers):
    d = _req("/api/start")
    tok, seen = d["token"], []
    for i, ans in enumerate(answers, 1):
        st, d = 200, _req("/api/answer", {"token": tok, "answer": ans})
        if d.get("token"):
            tok = d["token"]
        seen.append((i, ans, d.get("message")))
        if d.get("flag"):
            return d["flag"], seen
    return None, seen

# ------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pcap")
    ap.add_argument("--workdir", default=os.path.join(HERE, "extracted", "evidence"))
    ap.add_argument("--skip-desk", action="store_true")
    args = ap.parse_args()

    pcap = ensure_pcap(args.pcap)
    wd = args.workdir
    os.makedirs(wd, exist_ok=True)

    print("[*] factorising appliance RSA cert (Fermat, primes are adjacent) ...")
    rsa = rsa_from_cert(pcap, wd)
    print("[+] n factored: p,q = %d bits each" % rsa["p"].bit_length())

    print("[*] recomputing TLS master secrets -> keylog ...")
    keylog = build_keylog(pcap, rsa, wd)

    print("[*] decrypting HTTPS C2 and extracting update.py ...")
    objdir = os.path.join(wd, "c2obj")
    os.makedirs(objdir, exist_ok=True)
    subprocess.run(["tshark", "-r", pcap, "-o", "tls.keylog_file:" + keylog,
                    "--export-objects", "http," + objdir, "-q"],
                   check=True, stderr=subprocess.DEVNULL)
    implant_raw = open(os.path.join(objdir, "update.py")).read()
    implant = decode_implant(implant_raw)
    key = re.search(r'CIPHER\s*=\s*"([0-9a-fA-F]{32})"', implant).group(1)
    print("[+] C2 framework : BEAR-C2")
    print("[+] cipher key   :", key)

    # decode tasks/results to confirm the answers
    tasks, results = [], []
    for fn in os.listdir(objdir):
        if fn.startswith("news"):
            m = re.search(r"<!-- bc2:([A-Za-z0-9+/=]+) -->",
                          open(os.path.join(objdir, fn), "rb").read().decode("utf-8", "replace"))
            if m:
                tasks.append(unseal(key, m.group(1)).decode("utf-8", "replace"))
        elif fn.startswith("comment"):
            raw = open(os.path.join(objdir, fn), "rb").read().decode("utf-8", "replace")
            if raw.startswith("id="):
                body = urllib.parse.parse_qs(raw).get("body", [""])[0]
                try:
                    results.append(unseal(key, urllib.parse.unquote(body)).decode("utf-8", "replace"))
                except Exception:
                    pass
    passwd = any("root:x:0:0" in r for r in results)
    recordings = "/var/lib/rs/recordings" in "".join(tasks)
    ssh_persist = any("authorized_keys" in t for t in tasks)
    print("[+] tasks decoded:", len(tasks), "| results decoded:", len(results))
    print("[+] /etc/passwd read:", passwd, "| recordings tarred:", recordings,
          "| ssh persistence:", ssh_persist)

    answers = [
        "203.0.113.177",          # Q1 attacker / C2 IP
        "10.30.0.25",             # Q2 compromised appliance
        "nmap",                   # Q3 scanner (/nmaplowercheck...)
        "CVE-2026-1731",          # Q4 exploited CVE
        "whoami",                 # Q5 first command (innermost substitution)
        "BEAR-C2",                # Q6 C2 framework
        key,                      # Q7 cipher key
        "/etc/passwd",            # Q8 user list file
        "/var/lib/rs/recordings", # Q9 stolen directory
        "T1098.004",              # Q10 MITRE ATT&CK (SSH authorized_keys)
    ]

    if args.skip_desk:
        print("[*] answers:", answers)
        return

    print("[*] answering incident desk ...")
    flag, seen = run_desk(answers)
    for i, a, msg in seen:
        print(f"    Q{i}: {a} -> {msg}")
    if flag:
        print(f"[+] FLAG: {flag}")
    else:
        sys.exit("[-] desk did not return a flag")

if __name__ == "__main__":
    main()
