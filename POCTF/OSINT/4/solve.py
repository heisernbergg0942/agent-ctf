#!/usr/bin/env python3
"""Submit the John Dee / 1583 identification for Apparatus, Apport."""
import os
import requests

url = "https://pointeroverflowctf.com/challenges/apparatus-apport/submit"
headers = {
    "Cookie": f"session={os.environ['POCTF_SESSION']}",
    "Origin": "https://pointeroverflowctf.com",
    "Referer": "https://pointeroverflowctf.com/challenges/apparatus-apport/",
}
response = requests.post(url, headers=headers, json={"answer": "DEE_1583"}, timeout=20)
response.raise_for_status()
assert response.json()["correct"], response.text
print("[+] FLAG: accepted answer DEE_1583")
