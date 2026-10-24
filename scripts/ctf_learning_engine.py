"""ctf_learning_engine.py — CTF Scenario Learning Engine.

Teaches how CTF challenges work by walking through the attacker's
reasoning process step-by-step, not just extracting flags.

Usage:
    python3 scripts/ctf_learning_engine.py --challenge FirstRound/Crypto/AquaraPhotoBomb
    python3 scripts/ctf_learning_engine.py --category crypto --interactive
    python3 scripts/ctf_learning_engine.py --list-patterns
    python3 scripts/ctf_learning_engine.py --teach padding-oracle
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional

WORKSPACE = Path(
    os.environ.get("CTF_DASHBOARD_WORKSPACE", Path(__file__).resolve().parent.parent)
).resolve()


# ── CTF Knowledge Base ───────────────────────────────────────────────────────

@dataclass
class LearningStep:
    """A single step in the attacker's reasoning chain."""
    step: int
    phase: str              # recon | analysis | exploitation | post-exploit
    title: str
    description: str
    key_insight: str        # the "aha" moment
    tools: list[str]
    example_command: str
    what_you_learn: str     # generalizable takeaway


@dataclass
class CTFScenario:
    """A complete CTF scenario walkthrough."""
    name: str
    category: str
    difficulty: str
    prerequisite_concepts: list[str]
    summary: str
    steps: list[LearningStep]
    common_mistakes: list[str]
    real_world_parallel: str
    further_practice: list[str]


# ── Pattern Library ──────────────────────────────────────────────────────────

PATTERNS: dict[str, dict] = {
    "padding-oracle": {
        "name": "Padding Oracle Attack",
        "category": "crypto",
        "prerequisites": ["AES-CBC mode", "PKCS#7 padding", "Block cipher structure"],
        "summary": (
            "A server decrypts ciphertext and reveals whether the padding is valid or not. "
            "This single bit of information (valid/invalid) leaks the entire plaintext byte-by-byte."
        ),
        "steps": [
            LearningStep(
                step=1, phase="analysis", title="Identify the Oracle",
                description=(
                    "The server has an endpoint that decrypts data and returns different "
                    "responses for 'valid padding' vs 'invalid padding'. This is the oracle. "
                    "It doesn't need to reveal the plaintext — just the padding status."
                ),
                key_insight="Padding validation happens BEFORE the plaintext is processed. The error message IS the leak.",
                tools=["curl", "Burp Suite", "Python requests"],
                example_command='curl -s -X POST /decrypt -d "ciphertext=AAAA..." | grep -q "padding"',
                what_you_learn="Any side channel (error message, timing, response length) that distinguishes valid from invalid padding creates an oracle.",
            ),
            LearningStep(
                step=2, phase="analysis", title="Understand CBC Decryption",
                description=(
                    "In CBC mode, plaintext[i] = Decrypt(ciphertext[i]) XOR ciphertext[i-1]. "
                    "The IV is ciphertext[-1]. If you control ciphertext[i-1], you can control "
                    "plaintext[i] after decryption by flipping bits."
                ),
                key_insight="You don't need to break the cipher. You manipulate the PREVIOUS ciphertext block to control the current plaintext.",
                tools=["Python", "Crypto library"],
                example_command="# For block i, target byte j:\n# Set prev_block[j] = guess XOR padding_value\n# Try all 256 values of guess",
                what_you_learn="CBC mode turns a block cipher into a stream cipher where each block is XORed with the previous ciphertext block.",
            ),
            LearningStep(
                step=3, phase="exploitation", title="Byte-by-Byte Recovery",
                description=(
                    "For each byte position (starting from the last byte of a block):\n"
                    "1. Craft a modified previous block where the target byte position is set to 'guess'\n"
                    "2. Send to oracle\n"
                    "3. If padding is valid → guess is correct\n"
                    "4. If invalid → try next guess (0-255)\n\n"
                    "For the last byte, valid padding means 0x01. For the second-to-last, 0x02 0x02, etc."
                ),
                key_insight="Only 256 requests per byte on average (128 expected). A 16-byte block needs ~2048 requests. A 100-byte secret needs ~12,800 requests.",
                tools=["Python script", "padding-oracle library"],
                example_command="# Brute force one byte:\nfor guess in range(256):\n    crafted = prev_block[:j] + bytes([guess]) + prev_block[j+1:]\n    if oracle(crafted + target_block):\n        plaintext_byte = guess ^ 0x01  # for last byte\n        break",
                what_you_learn="An oracle that leaks 1 bit of information can be amplified to leak the entire plaintext through iterative queries.",
            ),
            LearningStep(
                step=4, phase="exploitation", title="Decrypt the Full Message",
                description=(
                    "After recovering all padding bytes, you know the plaintext's last block. "
                    "Repeat for each preceding block: use ciphertext[i-2] as the 'previous block' "
                    "to decrypt ciphertext[i-1]. The IV decrypts the first block."
                ),
                key_insight="Each block is independently recoverable once you know its ciphertext predecessor.",
                tools=["Python script"],
                example_command="# Full decryption:\nplaintext = b''\nfor i in range(num_blocks):\n    block_plaintext = recover_block(ct[i-1], ct[i])\n    plaintext += block_plaintext",
                what_you_learn="CBC with a padding oracle is fully breakable — not just partial recovery. Every byte of every block is extractable.",
            ),
        ],
        "common_mistakes": [
            "Trying to brute-force the AES key instead of using the oracle",
            "Not accounting for the IV as the 'previous block' for block 0",
            "Forgetting that the oracle leaks padding validity, not plaintext",
            "Trying to decrypt the whole message at once instead of byte-by-byte",
        ],
        "real_world_parallel": (
            "The 2019 ROBOT attack (Return Of Bleichenbacher's Oracle Threat) exploited "
            "TLS servers that leaked padding validity via different error codes/timing. "
            "Cloudflare, Facebook, and others were affected."
        ),
        "further_practice": [
            "Cryptopals Set 3, Challenge 17 (CBC Padding Oracle)",
            "HackTheBox: 'Crypto' challenges with oracle endpoints",
            "TryHackMe: 'Cryptography' room",
            "PortSwigger Web Security Academy: Padding Oracle labs",
        ],
    },

    "rsa-small-e": {
        "name": "RSA with Small Public Exponent",
        "category": "crypto",
        "prerequisites": ["RSA encryption", "Modular arithmetic", "e=3 or e=65537"],
        "summary": (
            "When RSA uses a small public exponent (e=3) and the message is small relative to N, "
            "the ciphertext c = m^e mod N can be broken by taking the eth root of c directly."
        ),
        "steps": [
            LearningStep(
                step=1, phase="analysis", title="Check the Public Exponent",
                description=(
                    "Extract the RSA public key (n, e) from the challenge. "
                    "If e=3 (or another small value), flag it as a potential vulnerability."
                ),
                key_insight="Small e is fast for encryption but can be insecure if m^e < N.",
                tools=["openssl", "Python", "nmap"],
                example_command="openssl rsa -pubin -text -noout < pubkey.pem",
                what_you_learn="RSA's security depends on both key size AND parameter choices. e=3 is valid but dangerous.",
            ),
            LearningStep(
                step=2, phase="analysis", title="Check if m^e < N",
                description=(
                    "If the plaintext m is small enough that m^e < N, then c = m^e mod N = m^e. "
                    "The modular reduction never 'wraps around'. You can compute m = c^(1/e) directly."
                ),
                key_insight="Modular arithmetic only 'activates' when the value exceeds N. Below N, it's just regular arithmetic.",
                tools=["Python", "gmpy2"],
                example_command="# If c = m^3 and m^3 < N:\nm = gmpy2.iroot(c, 3)[0]\nprint(long_to_bytes(m))",
                what_you_learn="The modulus N only protects values LARGER than N. Small messages with small exponents bypass it entirely.",
            ),
            LearningStep(
                step=3, phase="exploitation", title="Take the eth Root",
                description=(
                    "Compute the integer eth root of c. If m^e < N, this gives m directly. "
                    "For e=3: m = c^(1/3). Convert to bytes to get the flag."
                ),
                key_insight="No modular inverse needed — just a regular root extraction.",
                tools=["gmpy2", "Python"],
                example_command="from gmpy2 import iroot\nm = iroot(c, e)[0]\nflag = m.to_bytes((m.bit_length() + 7) // 8, 'big')",
                what_you_learn="When m^e < N, RSA reduces to a simple exponentiation. Root extraction undoes it.",
            ),
            LearningStep(
                step=4, phase="analysis", title="Håstad's Broadcast Attack (if multiple keys)",
                description=(
                    "If the same message is encrypted with the same small e but DIFFERENT moduli "
                    "(N1, N2, ...), use the Chinese Remainder Theorem to recover m^e, then take the root."
                ),
                key_insight="Same message + same e + different N → CRT recovers m^e without any private key.",
                tools=["Python", "sympy"],
                example_command="# CRT to find x such that x ≡ c1 (mod N1), x ≡ c2 (mod N2)\nfrom sympy.ntheory.modular import crt\nx = crt([N1, N2], [c1, c2])[0]\nm = iroot(x, e)[0]",
                what_you_learn="Encrypting the same message to multiple recipients with small e is equivalent to encrypting with a single large e.",
            ),
        ],
        "common_mistakes": [
            "Not checking e first — assuming all RSA is equally secure",
            "Trying Wiener's attack (for small d) when the actual vuln is small e",
            "Forgetting to convert the integer result back to bytes",
            "Not recognizing when CRT applies (same message, multiple keys)",
        ],
        "real_world_parallel" : (
            "Håstad's original 1996 paper showed that e=3 RSA with the same message sent to "
            "3+ recipients is trivially broken. Many CVEs (e.g., CVE-2017-15356) stemmed from "
            "improper RSA parameter choices."
        ),
        "further_practice": [
            "Cryptopals Set 5-6 (RSA challenges)",
            "HackTheBox: 'RSA Challenges' category",
            "OverTheWire: 'Krypton' wargame",
            "Cryptohack: 'RSA' and 'Lattice' sections",
        ],
    },

    "jwt-kid-injection": {
        "name": "JWT kid Header Injection",
        "category": "web",
        "prerequisites": ["JWT structure", "JSON Web Key Set (JWKS)", "JWT signing algorithms"],
        "summary": (
            "The JWT header's 'kid' (Key ID) field tells the server which key to use for "
            "verification. If the server uses it unsafely to load a file or query, an attacker "
            "can inject a path to control which key verifies their token."
        ),
        "steps": [
            LearningStep(
                step=1, phase="recon", title="Understand JWT Structure",
                description=(
                    "A JWT has three parts: header.payload.signature. "
                    "The header contains 'alg' (algorithm) and 'kid' (key identifier). "
                    "The server uses 'kid' to look up the correct public key for verification."
                ),
                key_insight="The kid is a TRUSTED input from the token. If the server uses it to load a file, it's an attack surface.",
                tools=["jwt.io", "Python", "Burp Suite"],
                example_command="# Decode JWT:\necho 'TOKEN' | cut -d. -f1 | base64 -d 2>/dev/null | python3 -m json.tool",
                what_you_learn="JWTs are just base64url-encoded JSON. The header is fully client-controlled.",
            ),
            LearningStep(
                step=2, phase="analysis", title="Find the Key Loading Mechanism",
                description=(
                    "The server fetches the verification key based on 'kid'. "
                    "Common patterns:\n"
                    "- kid='../../../dev/null' → loads empty file → server uses empty key\n"
                    "- kid='/etc/passwd' → loads arbitrary file as key\n"
                    "- kid='SELECT key FROM keys WHERE kid=...' → SQL injection"
                ),
                key_insight="If kid is used in a filesystem path or database query without sanitization, you control which key verifies your token.",
                tools=["Burp Suite", "curl"],
                example_command="# Test path traversal:\n# kid='../../../dev/null'\n# Sign token with empty string as key → server accepts it",
                what_you_learn="The kid field is a form of 'indirect object reference' — it tells the server WHERE to find the trust anchor.",
            ),
            LearningStep(
                step=3, phase="exploitation", title="Forge a Token",
                description=(
                    "1. Set kid to a path that loads an empty/known key\n"
                    "2. Craft a JWT with admin claims\n"
                    "3. Sign it with the key the server will actually use (empty string, or your own key)\n"
                    "4. Send to /verify or protected endpoint"
                ),
                key_insight="You don't break the crypto. You redirect the server to a key YOU control, then sign with it.",
                tools=["Python", "jwt library"],
                example_command='''import jwt, base64, json
# Craft header
header = {"alg": "RS256", "kid": "../../../dev/null", "typ": "JWT"}
# Sign with empty key (if server loads empty file)
token = jwt.encode({"sub": "admin", "scope": "admin"}, key="", algorithm="RS256", headers=header)''',
                what_you_learn="JWT security depends on the server's key LOADING logic, not just the signing algorithm.",
            ),
        ],
        "common_mistakes": [
            "Only testing alg-confusion (RS256→HS256) and missing the kid vector",
            "Not realizing the kid can point to files outside the keys directory",
            "Forgetting that the server might cache the JWKS (check if kid is even used)",
            "Testing kid injection on a server that uses a static key (no kid lookup)",
        ],
        "real_world_parallel": (
            "CVE-2023-38408 (OpenSSH) and multiple JWT library CVEs involved kid injection. "
            "The '2022 JWKS kid injection' vulnerability class affected multiple identity providers."
        ),
        "further_practice": [
            "PortSwigger Web Security Academy: JWT attacks",
            "HackTheBox: 'JWT' challenges",
            "OWASP WebGoat: JWT token forgery",
            "TryHackMe: 'JWT Security' room",
        ],
    },
}


# ── Learning Engine ──────────────────────────────────────────────────────────

class LearningEngine:
    """Generates interactive CTF scenario walkthroughs."""

    def __init__(self):
        self.patterns = PATTERNS

    def list_patterns(self) -> list[dict]:
        """List all available learning patterns."""
        return [
            {
                "id": pid,
                "name": p["name"],
                "category": p["category"],
                "prerequisites": p["prerequisites"],
                "summary": p["summary"][:200] + "...",
            }
            for pid, p in self.patterns.items()
        ]

    def teach(self, pattern_id: str) -> Optional[CTFScenario]:
        """Generate a full learning scenario for a pattern."""
        p = self.patterns.get(pattern_id)
        if not p:
            return None

        return CTFScenario(
            name=p["name"],
            category=p["category"],
            difficulty="medium",
            prerequisite_concepts=p["prerequisites"],
            summary=p["summary"],
            steps=p["steps"],
            common_mistakes=p["common_mistakes"],
            real_world_parallel=p["real_world_parallel"],
            further_practice=p["further_practice"],
        )

    def interactive_teach(self, pattern_id: str) -> None:
        """Interactive teaching mode — step-by-step with pauses."""
        scenario = self.teach(pattern_id)
        if not scenario:
            print(f"Unknown pattern: {pattern_id}")
            return

        print(f"\n{'='*60}")
        print(f"  CTF SCENARIO: {scenario.name}")
        print(f"  Category: {scenario.category} | Difficulty: {scenario.difficulty}")
        print(f"{'='*60}")

        print(f"\n  Summary:")
        print(f"  {scenario.summary}")

        print(f"\n  Prerequisites:")
        for prereq in scenario.prerequisite_concepts:
            print(f"    • {prereq}")

        print(f"\n{'─'*60}")
        input("  Press ENTER to begin the walkthrough...")

        for step in scenario.steps:
            print(f"\n{'─'*60}")
            print(f"  STEP {step.step}: {step.title}")
            print(f"  Phase: {step.phase}")
            print(f"{'─'*60}")

            print(f"\n  {step.description}")

            print(f"\n  💡 KEY INSIGHT:")
            print(f"  {step.key_insight}")

            if step.example_command:
                print(f"\n  🔧 Example:")
                for line in step.example_command.split("\n"):
                    print(f"    {line}")

            print(f"\n  📚 What you learn:")
            print(f"  {step.what_you_learn}")

            if step.tools:
                print(f"\n  🛠️  Tools: {', '.join(step.tools)}")

            input(f"\n  Press ENTER for next step...")

        print(f"\n{'='*60}")
        print(f"  COMMON MISTAKES")
        print(f"{'='*60}")
        for mistake in scenario.common_mistakes:
            print(f"    ❌ {mistake}")

        print(f"\n{'='*60}")
        print(f"  REAL WORLD PARALLEL")
        print(f"{'='*60}")
        print(f"  {scenario.real_world_parallel}")

        print(f"\n{'='*60}")
        print(f"  FURTHER PRACTICE")
        print(f"{'='*60}")
        for practice in scenario.further_practice:
            print(f"    • {practice}")

        print(f"\n{'='*60}")
        print(f"  🎓 SCENARIO COMPLETE")
        print(f"{'='*60}")

    def challenge_walkthrough(self, challenge_path: str) -> None:
        """Generate a walkthrough for a specific challenge directory."""
        d = WORKSPACE / challenge_path
        if not d.exists():
            print(f"Challenge not found: {challenge_path}")
            return

        print(f"\n{'='*60}")
        print(f"  CHALLENGE WALKTHROUGH: {d.name}")
        print(f"{'='*60}")

        # Read challenge files
        texts = []
        for f in sorted(d.rglob("*")):
            if f.is_file() and f.suffix.lower() in {".txt", ".md", ".py", ".json", ".yaml", ".yml"}:
                try:
                    texts.append(f.read_text(errors="ignore")[:5000])
                except OSError:
                    pass
        combined = "\n\n".join(texts)

        # Detect category
        combined_lower = combined.lower()
        if any(kw in combined_lower for kw in ["aes", "rsa", "xor", "cipher", "encrypt"]):
            pattern = "padding-oracle" if "oracle" in combined_lower else "rsa-small-e"
        elif any(kw in combined_lower for kw in ["jwt", "token", "kid", "jsonwebtoken"]):
            pattern = "jwt-kid-injection"
        else:
            pattern = None

        if pattern:
            print(f"\n  Detected pattern: {PATTERNS[pattern]['name']}")
            self.interactive_teach(pattern)
        else:
            print(f"\n  No known pattern detected for this challenge.")
            print(f"  Try: python3 scripts/ctf_learning_engine.py --list-patterns")


# ── CLI ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="CTF Scenario Learning Engine")
    parser.add_argument("--teach", type=str, help="Teach a pattern by ID")
    parser.add_argument("--list-patterns", action="store_true", help="List available patterns")
    parser.add_argument("--interactive", action="store_true", help="Interactive teaching mode")
    parser.add_argument("--challenge", type=str, help="Walk through a specific challenge")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    engine = LearningEngine()

    if args.list_patterns:
        patterns = engine.list_patterns()
        if args.json:
            print(json.dumps(patterns, indent=2))
        else:
            print(f"\nAvailable CTF Patterns ({len(patterns)}):\n")
            for p in patterns:
                print(f"  [{p['id']}]")
                print(f"    Name: {p['name']}")
                print(f"    Category: {p['category']}")
                print(f"    Summary: {p['summary']}\n")
        return

    if args.teach:
        if args.interactive:
            engine.interactive_teach(args.teach)
        else:
            scenario = engine.teach(args.teach)
            if scenario:
                print(json.dumps(asdict(scenario), indent=2))
            else:
                print(f"Unknown pattern: {args.teach}")
                print(f"Available: {', '.join(engine.patterns.keys())}")
        return

    if args.challenge:
        engine.challenge_walkthrough(args.challenge)
        return

    parser.print_help()


if __name__ == "__main__":
    main()
