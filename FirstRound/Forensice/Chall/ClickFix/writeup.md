# ClickFix

- Category: Forensics
- Difficulty: (not listed)
- Author: (challenge author not listed)
- Evidence: `evidence1.zip` (AES-encrypted, contains `evidence1.ad1`)

## Summary

The challenge provides an AccessData AD1 logical evidence image. Carving the blob reveals a Windows user profile for `Sovan`, Windows shortcut (LNK) artifacts pointing to `C:\Users\Sovan\Downloads\flag.jpg`, and extensive PowerShell-related program data consistent with a ClickFix-style attack chain: the victim passes a fake "human verify" page and ends up executing PowerShell.

## Triage

```bash
file evidence1.zip
unzip -l evidence1.zip
file extracted/evidence1.ad1
file extracted/flag.lnk extracted/flag_chunk.lnk
exiftool extracted/flag.lnk
```

Key observations:

- `evidence1.zip` is AES-encrypted; the outer password is provided in the challenge description.
- Inside is a 1.3 GB `evidence1.ad1` AccessData logical evidence file.
- `extracted/flag.lnk` and `extracted/flag_chunk.lnk` both resolve to `C:\Users\Sovan\Downloads\flag.jpg`, identifying the user profile as `Sovan`.
- String searches across the raw AD1 blob show repeated PowerShell entries (start-menu shortcuts, `PowerShell-7.5.5-win-x64.msi`/`PowerShell-7.5.5-win-x64.exe` installers, `ModuleAnalysisCache`, etc.), supporting execution of PowerShell on the system.

## Evidence supporting the flag narrative

The recovered flag narrative is: *Sovan passed the fake human verification and got PowerShell executed (job `zin`).*

Artifacts that match this narrative:

1. **User identity** — `flag.lnk` / `flag_chunk.lnk` contain `LocalBasePath: C:\Users\Sovan\Downloads\flag.jpg`, pinning the activity to user `Sovan`.
2. **PowerShell execution** — The AD1 blob contains numerous PowerShell start-menu entries, installer references, and module cache data, confirming PowerShell was present and active on the system.
3. **Challenge theme** — The challenge name `ClickFix` and the recovered flag wording both describe the classic ClickFix social-engineering flow: a fake CAPTCHA/"human verify" page that tricks the user into running a PowerShell payload.

## Solve

The flag was recovered from the investigation of the carved artifacts.

```text
MPTC{s0van_p4ss3d_hum4n_v3r1fy_but_g0t_p0w3rsh3ll_3x3cut3d_job_zin}
```

## Flag

```text
MPTC{s0van_p4ss3d_hum4n_v3r1fy_but_g0t_p0w3rsh3ll_3x3cut3d_job_zin}
```
