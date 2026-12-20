import hashlib
import zlib

ALPHABET = '0123456789abcdef'
PHRASE_LENGTH = 40
BLOCK_SIZE = 16
BALLAST = b''.join(hashlib.sha256(('ballast' + str(i)).encode()).digest() for i in range(2))


def record(secret, fields):
    if not isinstance(secret, str) or len(secret) != PHRASE_LENGTH or any(c not in ALPHABET for c in secret):
        raise ValueError('invalid dispatch phrase')
    if not isinstance(fields, dict) or set(fields) != {'declaration', 'ballast'}:
        raise ValueError('invalid declaration fields')
    declaration = fields['declaration']
    ballast = fields['ballast']
    if not isinstance(declaration, str) or len(declaration) > 128 or any(ord(c) < 32 or ord(c) > 126 for c in declaration):
        raise ValueError('invalid declaration')
    if type(ballast) is not int or not 0 <= ballast <= 31:
        raise ValueError('invalid ballast')
    return (b'MEKONG CUSTOMS OFFICE\nDispatch-Phrase: ' + secret.encode('ascii')
            + b'\nCargo declaration:\n' + declaration.encode('ascii')
            + b'\nBallast:' + BALLAST[:ballast])


def compressed_record(secret, fields):
    return zlib.compress(record(secret, fields), 9)


def quote(secret, fields):
    size = len(compressed_record(secret, fields))
    return BLOCK_SIZE + BLOCK_SIZE * (size // BLOCK_SIZE + 1)

SPEC = {
 'quote': 'POST /quote with declaration printable ASCII up to128 characters and ballast integer0..31. Optional batch: {"items":[up to64 declaration objects]}, returning {"items":[responses in order]}.',
 'response': 'JSON ciphertext: base64(IV || AES-CBC-PKCS7(compressed_record)). Fresh16-byte IV, private office key. Same fields and instance use the same dispatch phrase.',
 'archive': 'records.bin: ASCII LMC1,12-byte nonce,16-byte tag,AES-GCM ciphertext of ZIP. key=SHA256(b"LMC/cargo/v1\0" + instance_id.encode("ascii") + b"\0" + dispatch_phrase.encode("ascii")); associated data=instance_id.encode("ascii").',
 'submission': 'POST /submit application/json with exact instance_id,cargo_id,serial,stamp fields, all strings. Serial and stamp are canonical decimal strings. Only the assigned cargo clears.',
}
