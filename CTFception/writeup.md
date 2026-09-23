# CTFception - Lokmanya Tilak Archive

## Category
Cryptography / Web

## Summary
Client-side AES-256-GCM decryption challenge disguised as a historical archive website. The flag is encrypted in a JavaScript crypto engine and requires a multi-step process to obtain the decryption key: find the vault passphrase from historical hints, extract an encrypted beacon from a ZIP, decode it with XOR using a date-based key, then use the result as the AES key material.

## Steps

### 1. Reconnaissance
- Visit https://ctfception.onrender.com/
- HTML comments reveal: `Signal carrier frequency 25.09 MHz - Check /archive/evidence/telemetry.json`
- Fetch `/archive/evidence/telemetry.json` → reveals:
  - Downloadable artifact: `kesari_vault_1908.zip` (AES-encrypted ZIP)
  - Helper script: `extract_vault.py`
  - Passphrase hint: "romanized title of Tilak's monumental philosophical work composed secretly by pencil inside Mandalay Jail between 1908 and 1914 (lowercase, single word, 11 letters)"
  - Telegraph cipher hint: "chronicle launch coordinate key (DDMM format: 2509)"

### 2. Unlock the Vault
- Download `kesari_vault_1908.zip` and `extract_vault.py`
- The passphrase is **gitarahasya** (Bhagavad Gita Rahasya, written by Tilak in Mandalay prison)
- Extract: `python3 extract_vault.py gitarahasya`
- Contents:
  - `MANDALAY_DISPATCH_1908.txt` — narrative + instructions
  - `beacon_payload.enc` — base64-encoded XOR-encrypted beacon
  - `telegraph_decoder.py` — XOR decoder script

### 3. Decode the Telegraph Beacon
- Run: `python3 telegraph_decoder.py 2509`
- XOR key: `2509` (25th Sept, the launch date)
- Decoded beacon: **LOKMANYA_GATHA_CHRONICLE_1908**

### 4. Cryptographic Reconstruction
- The terminal command `reconstruct <beacon_key>` triggers client-side Web Crypto AES-256-GCM decryption
- From `crypto.js`:
  - `ARCHIVE_CIPHERTEXT_HEX`: the sealed flag (49 bytes + 16-byte GCM tag)
  - `ARCHIVE_IV_HEX`: `190825091881191618931897` (historical dates as IV)
  - Key derivation: `SHA-256(beaconKey)`
- Decrypt with Node.js:
  ```javascript
  const keyMaterial = crypto.createHash("sha256").update("LOKMANYA_GATHA_CHRONICLE_1908").digest();
  // AES-256-GCM decrypt with IV and auth tag
  ```

## Reproduce
```bash
# Download artifacts
curl -sL -o kesari_vault_1908.zip 'https://ctfception.onrender.com/downloads/kesari_vault_1908.zip'
curl -sL -o extract_vault.py 'https://ctfception.onrender.com/downloads/extract_vault.py'

# Unlock vault
python3 extract_vault.py gitarahasya

# Decode telegraph
cd kesari_vault_contents
python3 telegraph_decoder.py 2509

# Decrypt flag
node -e '
const crypto = require("crypto");
const beaconKey = "LOKMANYA_GATHA_CHRONICLE_1908";
const ciphertextHex = "e60d10cedd2fde9039866ce40dff2ba198f28ac778638a561980cb2d054069dc8d6e47c0f8c08c67481f8ad4e94fe25de1ac70d7b78d6943fe65dfc2fc996b19d7";
const ivHex = "190825091881191618931897";
const keyMaterial = crypto.createHash("sha256").update(beaconKey).digest();
const iv = Buffer.from(ivHex, "hex");
const ciphertext = Buffer.from(ciphertextHex, "hex");
const tag = ciphertext.slice(ciphertext.length - 16);
const encrypted = ciphertext.slice(0, ciphertext.length - 16);
const decipher = crypto.createDecipheriv("aes-256-gcm", keyMaterial, iv);
decipher.setAuthTag(tag);
let decrypted = decipher.update(encrypted);
decrypted = Buffer.concat([decrypted, decipher.final()]);
console.log("[FLAG]", decrypted.toString("utf8"));
'
```

## Flag
```
NullOrigin{L0km4ny4_G4th4_25S3pt_Sw4r4jy4_PRX02_}
```
