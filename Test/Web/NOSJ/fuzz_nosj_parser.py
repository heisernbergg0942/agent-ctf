import requests

BASE_URL = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

malformed_jsons = [
    ('Truncated', '{"username": "a",'),
    ('Missing Comma', '{"username": "a" "password": "b"}'),
    ('Unquoted Key', '{username: "a"}'),
    ('Single Quote String', '{"username": \'a\'}'),
    ('Comment in JSON', '{"username": "a", "password": "b", "bio": "c", "activated": true /* comment */}'),
    ('Trailing Comma', '{"username": "a", "password": "b", "bio": "c", "activated": false,}'),
    ('JSON Array', '[{"username": "a"}]'),
    ('JSON Scalar String', '"hello"'),
    ('JSON Number', '12345'),
    ('NaN', '{"val": NaN}'),
    ('Infinity', '{"val": Infinity}'),
    ('Raw Bytes Invalid UTF8', b'{"username": "\x80\x81\x82", "password": "pass", "bio": "bio", "activated": false}')
]

print("=== TESTING MALFORMED JSON ON /register/seller ===")
headers = {"Content-Type": "application/json"}

for name, payload in malformed_jsons:
    if isinstance(payload, str):
        data = payload.encode('utf-8')
    else:
        data = payload
    r = requests.post(f"{BASE_URL}/register/seller", data=data, headers=headers)
    print(f"[{name:<22}] -> Status: {r.status_code}, Body: {r.text}")
