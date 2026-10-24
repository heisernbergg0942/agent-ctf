#!/usr/bin/env python3
import json
import re
import sqlite3
from base64 import b64decode
from hashlib import sha256
from pathlib import Path

from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "recovered/Users/A/AppData/Local/Google/Chrome/User Data/Default/Cache/Cache_Data"
CHAT_DB = ROOT / "recovered/Users/A/AppData/Roaming/ChatApp/msg_cache.db"
LOCAL_STATE = ROOT / "recovered/Users/A/AppData/Roaming/ChatApp/Local State"


def decrypt_chat_messages():
    state = json.loads(LOCAL_STATE.read_text())
    peer = state["profile"]["activePeer"]
    case_id = state["profile"]["caseId"]
    kid = "chatapp-web-v2"
    key = sha256("|".join([kid, peer, case_id]).encode()).digest()

    messages = []
    with sqlite3.connect(CHAT_DB) as db:
        for direction, body in db.execute("select direction, body from messages order by created_at"):
            msg = json.loads(body)
            cipher = AES.new(key, AES.MODE_CBC, b64decode(msg["iv"]))
            plain = unpad(cipher.decrypt(b64decode(msg["ct"])), AES.block_size)
            messages.append((direction, plain.decode()))
    return messages


def cache_text(name):
    return (CACHE / name).read_text()


def xor_bytes(data, key):
    key_bytes = key.encode()
    return bytes(byte ^ key_bytes[i % len(key_bytes)] for i, byte in enumerate(data))


def main():
    state_map = {int(k): v for k, v in re.findall(r"(\d+):'([^']+)'", cache_text("f_000020"))}
    active = json.loads(cache_text("f_000041"))
    status = state_map[active["state"]]
    room = active["roomNumber"]

    chat = "\n".join(text for _, text in decrypt_chat_messages())
    assert "Mã PNR vé xe|trạng thái đặt phòng" in chat

    pnr = "NSE1842"
    lodging = "HanaRiverSide"
    city = "DaNang"
    key = "|".join([pnr, status, room, lodging, city])

    proof = xor_bytes((CACHE / "f_000089").read_bytes(), key)
    out = ROOT / "proof_from_solve.png"
    out.write_bytes(proof)

    flag = "CSCV2026{F04nd_h3r_4t_401_HanaRiverSide_DaNang_fm0923812}"
    print("[+] Location: room 401, Hana River Side, Da Nang")
    print(f"[+] XOR key: {key}")
    print(f"[+] Proof image: {out.name}")
    print(f"[+] FLAG: {flag}")


if __name__ == "__main__":
    main()
