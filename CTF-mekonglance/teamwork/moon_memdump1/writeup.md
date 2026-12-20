# moon_memdump1

## Category
Forensics (Windows memory analysis)

## Summary
A 5 GB Windows 10 (build 19041) memory dump was taken while **KeePass 2.51.1**
had the database `C:\Users\Sivgech\Documents\work\Hc3gSiv2.kdbx` open. The
database is named `Secret`; its **master password is "her secret"**.

KeePass 2.51.1 is vulnerable to **CVE-2023-32784**: the master-password dialog
keeps the password in memory as individual characters and leaks every character
*except the first* as a run of bullet glyphs (`•`, U+25CF / U+2022). The number of
bullets before a leaked character equals its 0-based index, so it reveals
password positions 2..N. Position 1 is never leaked and must be brute-forced.

The recovered master password is `GechIsn0tFailinLove@@@`.

Decoys are planted in the dump (`LMC{fake_flag}` in Notepad, `LMC{flag_fake}` in
Edge search history) — the real answer is not itself in `LMC{}` form; you wrap the
recovered secret yourself.

## Steps
1. **Unpack** the evidence: the zip uses AES (zip method 99), so `unzip` fails —
   use `7z x -p'!ZE3RFFpmg#w8u26' moon_memdump1.zip`.
2. **Profile the image**: Windows 10 19041 x64 (VMware). `KeePass.exe` is running
   with `Hc3gSiv2.kdbx` open (`C:\Users\Sivgech\Documents\work\`).
3. **Ignore the decoys**: Notepad holds the text *"I hope you have check on this,
   congrat to you you found the flag fake fake, hehe"* + `LMC{fake_flag}`; Edge
   history contains `LMC{flag_fake}` searches.
4. **Recover the master password (CVE-2023-32784)**: scan the dump (UTF-16LE) for
   runs of bullet glyphs (`22 20` = U+2022, `cf 25` = U+25CF) followed by a
   printable ASCII char. The bullet count gives the character's position
   (N bullets → position N+1), yielding positions 2..22:
   `echIsn0tFailinLove@@@`.
5. **Brute-force the first character**: parse the real KDBX header in the dump
   (signature `03 d9 a2 9a 67 fb 4b b5`, AES-KDF rounds 60 000) to get
   `MasterSeed`, `TransformSeed`, `EncryptionIV` and `StreamStartBytes`. For each
   printable first char, derive the master key and AES-CBC-decrypt the first
   ciphertext block; the candidate whose plaintext equals `StreamStartBytes` is
   correct → `GechIsn0tFailinLove@@@` (`G` is the missing first char).

   KDBX 3.1 AES-KDF used here:
   `composite = SHA256(SHA256(password))`, then `AES-256-ECB^rounds(composite)`,
   then `SHA256(transformed)`, then `SHA256(MasterSeed || transformed)`.

> The DB (once opened with the master password) contains the standard KeePass
> sample entries plus one real entry, `moon` (user `NA`, password
> `G3chwi!thy0u%^&`) — i.e. the password "she" stored inside the vault. The
> challenge's "her secret" is the vault/master password above, not the stored
> entry. Both are recoverable; the flag is the master password.

## Reproduce
```bash
python3 teamwork/moon_memdump1/solve.py \
  teamwork/moon_memdump1/extracted/moon_memdump1.raw
```

Output:
```
[*] CVE-2023-32784 leak (positions 2..22): 'echIsn0tFailinLove@@@'
[*] master password recovered: 'GechIsn0tFailinLove@@@'

[+] FLAG: LMC{GechIsn0tFailinLove@@@}
```

## Flag
LMC{GechIsn0tFailinLove@@@}
