"""jev_triage.py — Fast challenge triage engine (Jev-ready interface).

Classifies CTF challenges into categories with confidence scores.
When Jev API access is available, swap _local_classify() with _jev_classify().

Usage:
    python3 scripts/jev_triage.py --scan
    python3 scripts/jev_triage.py --path FirstRound/Crypto/AquaraPhotoBomb
    python3 scripts/jev_triage.py --text "AES-256-CBC with known plaintext..."
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

WORKSPACE = Path(
    os.environ.get("CTF_DASHBOARD_WORKSPACE", Path(__file__).resolve().parent.parent)
).resolve()

# ── Category keyword signatures ──────────────────────────────────────────────

CATEGORY_SIGNATURES: dict[str, dict] = {
    "crypto": {
        "keywords": [
            "aes", "rsa", "ecc", "elliptic", "cipher", "encrypt", "decrypt",
            "xor", "modulus", "prime", "discrete log", "dh", "diffie",
            "lattice", "lwe", "sha256", "md5", "hash", "key", "otp",
            "one-time pad", "stream cipher", "block cipher", "cbc", "ecb",
            "ctr", "gcm", "padding oracle", "coppersmith", "prng", "lcg",
            "number theory", "finite field", "galois", "polynomial",
            "chinese remainder", "fermat", "euler", "modular",
        ],
        "file_patterns": [".py", ".sage", ".txt", ".enc", ".key", ".pem", ".pub"],
        "extensions": {".sage", ".enc", ".key", ".pem", ".pub", ".cipher"},
    },
    "pwn": {
        "keywords": [
            "overflow", "stack", "heap", "rop", "gadget", "ret2libc",
            "shellcode", "buffer", "format string", "uaf", "use-after-free",
            "double free", "kernel", "exploit", "binary", "elf", "libc",
            "pie", "canary", "nx", "dep", "aslr", "got", "plt",
            "syscall", "execve", "/bin/sh", "payload", "pwn", "exploit",
        ],
        "file_patterns": [".elf", ".so", ".bin", ".exe"],
        "extensions": {".elf", ".o", ".so", ".bin", ".exe", ".raw"},
    },
    "web": {
        "keywords": [
            "sql", "injection", "xss", "csrf", "ssrf", "lfi", "rfi",
            "path traversal", "rce", "lfi", "file inclusion", "deserialization",
            "jwt", "session", "cookie", "oauth", "saml", "api", "rest",
            "graphql", "http", "request", "response", "header", "cors",
            "redirect", "open redirect", "xxe", "xpath", "ldap",
            "command injection", "blind", "boolean", "time-based",
            "web", "website", "browser", "dom", "javascript",
        ],
        "file_patterns": [".html", ".js", ".php", ".json", ".xml"],
        "extensions": {".html", ".php", ".js", ".jsx", ".ts", ".tsx"},
    },
    "reverse": {
        "keywords": [
            "reverse", "disassemble", "decompile", "deobfuscate", "obfuscated",
            "vm", "bytecode", "opcode", "interpreter", "custom instruction",
            "anti-debug", "anti-vm", "packer", "upx", "string", "symbol",
            "ghidra", "ida", "radare2", "binary analysis", "firmware",
            "malware", "unpack", "dump", "trace", "debugger", "ltrace",
            "strace", "ghidr", "reversing", "revers",
        ],
        "file_patterns": [".bin", ".exe", ".dll", ".so", ".o", ".out"],
        "extensions": {".bin", ".exe", ".dll", ".so", ".o", ".out", ".dex"},
    },
    "forensics": {
        "keywords": [
            "pcap", "network", "traffic", "capture", "wireshark", "tshark",
            "memory", "dump", "volatility", "registry", "evtx", "event log",
            "disk", "image", "raw", "dd", "ext4", "ntfs", "fat32",
            "file carving", "deleted", "recover", "hidden", "steganography",
            "stego", "lsb", "audio", "image", "png", "jpg", "exif",
            "metadata", "zip", "tar", "gz", "7z", "rar", "archive",
            "forensic", "incident", "artifact", "evidence",
        ],
        "file_patterns": [".pcap", ".pcapng", ".mem", ".raw", ".dd", ".img", ".zip", ".tar", ".gz"],
        "extensions": {".pcap", ".pcapng", ".mem", ".raw", ".dd", ".img", ".evtx"},
    },
    "osint": {
        "keywords": [
            "osint", "open source", "recon", "intelligence", "footprint",
            "domain", "subdomain", "dns", "whois", "shodan", "censys",
            "metadata", "geolocation", "social media", "username", "email",
            "breach", "leak", "pastebin", "github", "gitlab", "twitter",
            "linkedin", "facebook", "instagram", "tiktok", "snapchat",
            "tracking", "tracing", "identify", "find", "locate",
        ],
        "file_patterns": [],
        "extensions": set(),
    },
}

# ── File-content heuristics ──────────────────────────────────────────────────

FILE_HINTS = [
    # (regex pattern, category, weight)
    (r"AES|DES|RSA|ECC|ChaCha|Salsa|curve256|secp256|modular|inverse", "crypto", 3),
    (r"-----BEGIN (RSA|EC|OPENSSH|PGP)", "crypto", 3),
    (r"\bxor\b|\bXOR\b|⊕", "crypto", 2),
    (r"padding.?oracle|coppersmith|lattice|lwe|prng|lcg", "crypto", 3),
    (r"Elf32|ELF64|\.text|\.plt|\.got|checksec|pwntools|pwnlib", "pwn", 3),
    (r"shellcode|execve|/bin/sh|syscall|int 0x80|sysenter", "pwn", 3),
    (r"heap|use.after.free|double.free|tcache|fastbin|unsorted", "pwn", 3),
    (r"GET |POST |PUT |DELETE |Authorization:|Cookie:|Content-Type:", "web", 3),
    (r"SELECT.*FROM|UNION.*SELECT|INSERT.*INTO|DROP.*TABLE", "web", 3),
    (r"<script|javascript|innerHTML|document\.|window\.|onerror|onload", "web", 2),
    (r"sqlmap|ffuf|nikto|gobuster|dirbuster|nuclei", "web", 3),
    (r"jwt|jsonwebtoken|HS256|RS256|alg=none|kid=", "web", 3),
    (r"disassemble|decompile|deobfuscat|obfuscat|vm.*opcode|bytecode|opcode", "reverse", 3),
    (r"anti.debug|IsDebuggerPresent|ptrace|trace.*detect|vm.*detect", "reverse", 2),
    (r"ghidra|radare2|r2|objdump|readelf|nm |strings ", "reverse", 2),
    (r"pcap|pcapng|tshark|wireshark|tcp\.udp|ip\.src|ip\.dst", "forensics", 3),
    (r"volatility|malfind|pslist|filescan|hivelist|printkey", "forensics", 3),
    (r"\.(png|jpg|jpeg|gif|bmp|tiff).*hidden|steg|lsb.*extract|exiftool", "forensics", 2),
    (r"\.(zip|tar|gz|7z|rar).*crack|binwalk|foremost|scalpel", "forensics", 2),
    (r"whois|shodan|censys|subdomain|dns.*recon|osint", "osint", 3),
]


@dataclass
class TriageResult:
    """Structured triage result — matches Jev's typed output format."""
    challenge_path: str
    name: str
    category: str          # crypto|pwn|web|reverse|forensics|osint|general
    confidence: float      # 0.0–1.0
    suggested_agent: str   # OpenCode agent to dispatch to
    suggested_tools: list[str]  # hexstrike-ai tools to load
    reasoning: str
    alternative_categories: list[dict]  # [{category, confidence}]
    source: str            # "local" or "jev"

    def to_dict(self) -> dict:
        return asdict(self)


def _read_challenge_files(challenge_dir: Path, max_bytes: int = 65536) -> str:
    """Read text content from files in a challenge directory."""
    texts: list[str] = []
    for f in sorted(challenge_dir.rglob("*")):
        if not f.is_file():
            continue
        if f.suffix.lower() in {".py", ".md", ".txt", ".json", ".yaml", ".yml",
                                 ".toml", ".c", ".cpp", ".h", ".js", ".php",
                                 ".sh", ".sage", ".rs", ".go", ".java"}:
            try:
                texts.append(f.read_text(errors="ignore", encoding="utf-8")[:max_bytes])
            except OSError:
                pass
    # Also try flag.txt and writeup.md even if extension is unusual
    for name in ("flag.txt", "writeup.md", "challenge.txt", "description.txt",
                  "README.md", "NOTES.md"):
        p = challenge_dir / name
        if p.is_file():
            try:
                texts.append(p.read_text(errors="ignore", encoding="utf-8")[:max_bytes])
            except OSError:
                pass
    return "\n\n".join(texts)


def _score_category(text: str, category: str) -> float:
    """Score text against a category's keyword + file-content signatures."""
    sig = CATEGORY_SIGNATURES.get(category)
    if not sig:
        return 0.0

    text_lower = text.lower()
    score = 0.0

    # Keyword matching
    for kw in sig["keywords"]:
        if kw.lower() in text_lower:
            score += 1.0

    # File-content regex hints (stronger weight)
    for pattern, cat, weight in FILE_HINTS:
        if cat == category:
            if re.search(pattern, text, re.IGNORECASE):
                score += weight

    # Extension bonus
    exts = sig.get("extensions", set())
    for ext in exts:
        if ext in text_lower:
            score += 0.5

    return score


def _local_classify(challenge_path: str, text: str, name: str) -> TriageResult:
    """Local heuristic classifier — replaces Jev when API unavailable."""
    scores: dict[str, float] = {}
    for cat in CATEGORY_SIGNATURES:
        scores[cat] = _score_category(text, cat)

    # Normalize to probabilities
    total = sum(scores.values())
    if total == 0:
        probs = {cat: 1.0 / len(CATEGORY_SIGNATURES) for cat in CATEGORY_SIGNATURES}
    else:
        probs = {cat: s / total for cat, s in scores.items()}

    # Sort by confidence
    ranked = sorted(probs.items(), key=lambda x: x[1], reverse=True)
    top_cat, top_conf = ranked[0]
    second_cat, second_conf = ranked[1] if len(ranked) > 1 else ("general", 0.0)

    # Confidence scaling: raw score magnitude matters
    raw = scores[top_cat]
    if raw >= 15:
        confidence = min(0.95, 0.7 + raw * 0.01)
    elif raw >= 8:
        confidence = min(0.85, 0.55 + raw * 0.015)
    elif raw >= 3:
        confidence = min(0.70, 0.40 + raw * 0.02)
    else:
        confidence = max(0.20, top_conf * 0.8)

    # Map to OpenCode agent + tools
    AGENT_MAP = {
        "crypto": ("crypto-solver", ["ctf-crypto", "rsa-attack-techniques", "lattice-crypto-attacks"]),
        "pwn": ("pwn-solver", ["ctf-pwn", "stack-overflow-and-rop", "heap-exploitation"]),
        "web": ("web-solver", ["ctf-web", "api-sec", "auth-sec", "injection-checking"]),
        "reverse": ("reverse-solver", ["ctf-reverse", "reverse-pwn", "vm-and-bytecode-reverse"]),
        "forensics": ("forensics-solver", ["ctf-forensics", "traffic-analysis-pcap", "memory-forensics-volatility"]),
        "osint": ("osint-solver", ["ctf-osint", "recon-and-methodology"]),
        "general": ("general", []),
    }
    agent, tools = AGENT_MAP.get(top_cat, ("general", []))

    # Build reasoning
    top_keywords = [kw for kw in CATEGORY_SIGNATURES[top_cat]["keywords"]
                    if kw.lower() in text.lower()][:5]
    reasoning = (
        f"Detected {top_cat} challenge with {raw:.1f} keyword/content hits. "
        f"Top signals: {', '.join(top_keywords) if top_keywords else 'structural patterns'}. "
        f"Second guess: {second_cat} ({second_conf:.2f})."
    )

    alternatives = [{"category": c, "confidence": round(p, 3)} for c, p in ranked[:3] if p > 0.05]

    return TriageResult(
        challenge_path=challenge_path,
        name=name,
        category=top_cat,
        confidence=round(confidence, 3),
        suggested_agent=agent,
        suggested_tools=tools,
        reasoning=reasoning,
        alternative_categories=alternatives,
        source="local",
    )


def triage_challenge(challenge_dir: str | Path) -> TriageResult:
    """Triage a single challenge directory."""
    d = Path(challenge_dir)
    if not d.is_absolute():
        d = WORKSPACE / d
    name = d.name
    rel = str(d.relative_to(WORKSPACE)) if str(d).startswith(str(WORKSPACE)) else str(d)

    text = _read_challenge_files(d)
    # Include filename as signal
    text = f"{name}\n{text}"
    return _local_classify(rel, text, name)


def triage_workspace() -> list[TriageResult]:
    """Triage all challenges found by the CTF-Dashboard scanner."""
    sys.path.insert(0, str(WORKSPACE / "CTF-Dashboard"))
    from scanner import scan
    results = []
    for c in scan():
        d = WORKSPACE / c["path"]
        if d.is_dir():
            text = _read_challenge_files(d)
            text = f"{c['name']}\n{text}"
            results.append(_local_classify(c["path"], text, c["name"]))
    return results


# ── Jev API swap-ready client ────────────────────────────────────────────────

class JevClient:
    """Typed Jev API client — drop-in when TypeSafe grants access.

    Expected API (based on typesafe.ai docs):
        POST /v1/decisions
        {
          "input": "challenge description text",
          "output_schema": {
            "category": {"type": "enum", "values": ["crypto","pwn","web","reverse","forensics","osint","general"]},
            "confidence": {"type": "float", "range": [0,1]},
            "reasoning": {"type": "string"}
          }
        }
    → Returns typed decision with calibrated probabilities.
    """

    def __init__(self, api_key: str | None = None, base_url: str = "https://api.typesafe.ai"):
        self.api_key = api_key or os.environ.get("TYPESAFE_API_KEY")
        self.base_url = base_url.rstrip("/")
        self._available = False  # flip True when API key + endpoint confirmed

    def is_available(self) -> bool:
        return bool(self.api_key and self._available)

    def classify(self, text: str, name: str = "unknown") -> TriageResult:
        """Classify via Jev API — falls back to local if unavailable."""
        if not self.is_available():
            return _local_classify("unknown", text, name)

        import urllib.request
        import urllib.error

        payload = json.dumps({
            "input": text,
            "output_schema": {
                "category": {"type": "enum", "values": list(CATEGORY_SIGNATURES.keys()) + ["general"]},
                "confidence": {"type": "float", "range": [0, 1]},
                "reasoning": {"type": "string"},
            },
        }).encode()

        req = urllib.request.Request(
            f"{self.base_url}/v1/decisions",
            data=payload,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )
        try:
            resp = urllib.request.urlopen(req, timeout=30)
            data = json.loads(resp.read().decode())
            decision = data.get("decision", data)
            return TriageResult(
                challenge_path="unknown",
                name=name,
                category=decision.get("category", "general"),
                confidence=decision.get("confidence", 0.5),
                suggested_agent=CATEGORY_SIGNATURES.get(decision.get("category", "general"), {}).get("agent", "general"),
                suggested_tools=[],
                reasoning=decision.get("reasoning", "Jev API classification"),
                alternative_categories=[],
                source="jev",
            )
        except (urllib.error.URLError, json.JSONDecodeError, OSError):
            return _local_classify("unknown", text, name)


# ── CLI ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Jev-powered CTF challenge triage")
    parser.add_argument("--scan", action="store_true", help="Triage all workspace challenges")
    parser.add_argument("--path", type=str, help="Triage a single challenge directory")
    parser.add_argument("--text", type=str, help="Triage raw text description")
    parser.add_argument("--jev", action="store_true", help="Use Jev API (requires TYPESAFE_API_KEY)")
    parser.add_argument("--json", action="store_true", help="Output JSON only")
    parser.add_argument("--min-confidence", type=float, default=0.5, help="Minimum confidence to auto-dispatch")
    args = parser.parse_args()

    results: list[TriageResult] = []

    if args.scan:
        results = triage_workspace()
    elif args.path:
        results = [triage_challenge(args.path)]
    elif args.text:
        results = [_local_classify("inline", args.text, "inline")]
    else:
        parser.print_help()
        sys.exit(1)

    if args.json:
        print(json.dumps([r.to_dict() for r in results], indent=2))
        return

    # Human-readable output
    for r in results:
        if r.confidence < args.min_confidence:
            continue
        print(f"\n{'='*60}")
        print(f"  {r.name}")
        print(f"  Path:     {r.challenge_path}")
        print(f"  Category: {r.category.upper()}  (confidence: {r.confidence:.1%})")
        print(f"  Agent:    {r.suggested_agent}")
        print(f"  Tools:    {', '.join(r.suggested_tools) if r.suggested_tools else 'none'}")
        print(f"  Source:   {r.source}")
        print(f"  Reason:   {r.reasoning}")
        if r.alternative_categories:
            alts = ", ".join(f"{a['category']} ({a['confidence']:.0%})" for a in r.alternative_categories)
            print(f"  Also:     {alts}")

    print(f"\n{'='*60}")
    print(f"  TOTAL: {len(results)} challenge(s) triaged")
    print(f"  High confidence (≥{args.min_confidence:.0%}): {sum(1 for r in results if r.confidence >= args.min_confidence)}")


if __name__ == "__main__":
    main()
