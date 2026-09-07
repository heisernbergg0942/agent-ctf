import base64
import hashlib
import hmac

cookie_str = "eyJyb2xlIjoiYnV5ZXIiLCJ1c2VyIjoiYl92ZG10d3AifQ.apkwIw.b3yzo3Fe3YV5J39yQ9I_4XBXlgE"
payload_ts, target_sig = cookie_str.rsplit('.', 1)
msg_bytes = payload_ts.encode('utf-8')
target_sig_bytes = target_sig.encode('utf-8')

def check_secret(secret_key):
    if isinstance(secret_key, str):
        secret_key = secret_key.encode('utf-8')
    derived_key = hmac.new(b"cookie-session", secret_key, hashlib.sha1).digest()
    mac = hmac.new(derived_key, msg_bytes, hashlib.sha1).digest()
    sig = base64.urlsafe_b64encode(mac).rstrip(b'=')
    return sig == target_sig_bytes

# Test with dummy key
print(f"Check dummy key 'test': {check_secret('test')}")
