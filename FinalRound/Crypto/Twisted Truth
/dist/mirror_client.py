import base64
import hashlib
import json


INF = None
CURVE_ID = "mirror-p160-a5014"

P = 730750818665451459101842416358141509828953925829
A = 5014
B = 5969
GX = 518705864375878321798613960554437175516655882009
GY = 129508562501907463450946087922383226645945968535


def b64u(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


def b64u_decode(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def modinv(x: int, p: int) -> int:
    return pow(x, -1, p)


def point_add(Pt, Qt, a: int = A, p: int = P):
    if Pt is INF:
        return Qt
    if Qt is INF:
        return Pt
    x1, y1 = Pt
    x2, y2 = Qt
    if x1 == x2:
        if (y1 + y2) % p == 0:
            return INF
        lam = (3 * x1 * x1 + a) * modinv(2 * y1, p) % p
    else:
        lam = (y2 - y1) * modinv(x2 - x1, p) % p
    x3 = (lam * lam - x1 - x2) % p
    y3 = (lam * (x1 - x3) - y1) % p
    return (x3, y3)


def scalar_mult(k: int, point, a: int = A, p: int = P):
    if k == 0 or point is INF:
        return INF
    result = INF
    addend = point
    while k:
        if k & 1:
            result = point_add(result, addend, a, p)
        addend = point_add(addend, addend, a, p)
        k >>= 1
    return result


def encode_card(handle: str, x: int, y: int) -> str:
    return b64u(
        canonical(
            {
                "v": 1,
                "curve": CURVE_ID,
                "handle": handle,
                "pub": [int(x), int(y)],
            }
        )
    )


def decode_card(text: str) -> dict:
    return json.loads(b64u_decode(text))


def unpack_seal(text: str) -> dict:
    label, nonce, ct, tag = text.strip().split(".", 3)
    return {"label": label, "nonce": nonce, "ct": ct, "tag": tag}


def derive_key(label: str, value: int) -> bytes:
    return hashlib.sha256(f"{label}|{CURVE_ID}|{value}".encode()).digest()


def open_capsule(capsule: dict, key: bytes, aad: bytes = b"") -> bytes:
    from Crypto.Cipher import AES

    nonce = b64u_decode(capsule["nonce"])
    ct = b64u_decode(capsule["ct"])
    tag = b64u_decode(capsule["tag"])
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    cipher.update(capsule["label"].encode() + b"|" + aad)
    return cipher.decrypt_and_verify(ct, tag)


def receipt_aad(session: str, fingerprint: str, pane: str) -> bytes:
    return f"{session}|{fingerprint}|{pane}".encode()
