# CNCC 2026 Final Combined Writeup

**Date:** 2026-06-25  
**Workspace:** `/home/kali/Documents/CNCC-2026`  
**Solved challenges included:** 6

This document combines the solved challenge writeups and adds image evidence for fast review. Detailed per-challenge notes remain beside each challenge folder.

## Solved Summary

| # | Challenge | Category | Flag | Evidence |
|---|---|---|---|---|
| 1 | Off the Record | PWN | `MPTC{th3_1nt3rn_15_n0t_g3tt1ng_4_r41s3}` | [off-the-record-proof.png](evidence/off-the-record-proof.png) |
| 2 | SpeedRun | PWN | `MPTC{sw34ty_p4lms_fr4m3_p3rf3ct_n3w_pb}` | [speedrun-proof.png](evidence/speedrun-proof.png) |
| 3 | Angry Employee | Web | `MPTC{y0u_d3s3rve_1t_4_firing_m3}` | [angry-employee-proof.png](evidence/angry-employee-proof.png) |
| 4 | SivGech | Forensics | `MPTC{p455w0rd_nh0m_d4k_j3ng_s3cur3_kl4ng_0rt_b0ng_b0ng}` | [sivgech-proof.png](evidence/sivgech-proof.png) |
| 5 | Can see, Can't have | Web | `MPTC{1_c@n_g3t_4nyth1ng_w1th_SST1}` | [can-see-proof.png](evidence/can-see-proof.png) |
| 6 | Cake | Forensics / Office Macro | `MPTC{m4cr0_l4y3r_c4k3_1ns1d3_w0rd_d0cum3nt}` | [cake-proof.png](evidence/cake-proof.png) |

## Challenge Writeups

### 1. Off the Record

- **Category:** PWN
- **Folder:** `PWN/OfftheRecord`
- **Core idea:** The `tip` command passes user input directly to `printf`. Leaking PIE and then reading the startup flag buffer at `PIE + 0x42e0` with `%s` reveals the flag.
- **Flag:**

```text
MPTC{th3_1nt3rn_15_n0t_g3tt1ng_4_r41s3}
```

**Evidence capture:**

![Off the Record proof](evidence/off-the-record-proof.png)

### 2. SpeedRun

- **Category:** PWN
- **Folder:** `PWN/Speedrun`
- **Core idea:** The runner tag leaks a PIE code pointer and the tutorial input overflows a stack buffer. A partial return-address overwrite jumps to the hidden `win()` function.
- **Flag:**

```text
MPTC{sw34ty_p4lms_fr4m3_p3rf3ct_n3w_pb}
```

**Evidence capture:**

![SpeedRun proof](evidence/speedrun-proof.png)

### 3. Angry Employee

- **Category:** Web
- **Folder:** `Web/Chall/AngryEmployee`
- **Core idea:** The password manager has BOLA/IDOR on `GET /api/users/:id/credentials`. A normal member token can read the fired employee vault directly.
- **Flag:**

```text
MPTC{y0u_d3s3rve_1t_4_firing_m3}
```

**Evidence capture:**

![Angry Employee proof](evidence/angry-employee-proof.png)

### 4. SivGech

- **Category:** Forensics
- **Folder:** `Forensice/Chall/SivGech`
- **Core idea:** An AES zip contained an AD1 image. Files were carved from the container, SAM/SYSTEM gave an NTLM hash, the password pattern came from a Telegram screenshot, and the recovered password opened `salary_note.zip`.
- **Flag:**

```text
MPTC{p455w0rd_nh0m_d4k_j3ng_s3cur3_kl4ng_0rt_b0ng_b0ng}
```

**Evidence capture:**

![SivGech proof](evidence/sivgech-proof.png)

Additional visual artifact: [IMG_1311.PNG](../Forensice/Chall/SivGech/IMG_1311.PNG)
![IMG_1311](../Forensice/Chall/SivGech/IMG_1311.PNG)

Additional visual artifact: [beng.jpg](../Forensice/Chall/SivGech/beng.jpg)
![beng](../Forensice/Chall/SivGech/beng.jpg)

Additional visual artifact: [page-0.png](../Forensice/Chall/SivGech/page-0.png)
![page-0](../Forensice/Chall/SivGech/page-0.png)

### 5. Can see, Can't have

- **Category:** Web
- **Folder:** `Test/CNCC-Test/Can_see_Can't have`
- **Core idea:** Path traversal only listed directories, but the reflected `path` value was evaluated as a Go template with Echo context bound as `.`. Calling `{{.File "/flag.txt"}}` streamed the flag file.
- **Flag:**

```text
MPTC{1_c@n_g3t_4nyth1ng_w1th_SST1}
```

**Evidence capture:**

![Can see, Can't have proof](evidence/can-see-proof.png)

### 6. Cake

- **Category:** Forensics / Office Macro
- **Folder:** `Test/CNCC-Test/Team_Work`
- **Core idea:** `cake.docm` contained a VBA payload in `EvidenceLocker`. Decoding the macro payload through XOR, hex, binary, decimal, hex, and base64 produced the flag.
- **Flag:**

```text
MPTC{m4cr0_l4y3r_c4k3_1ns1d3_w0rd_d0cum3nt}
```

**Evidence capture:**

![Cake proof](evidence/cake-proof.png)

## Notes

- `Test/CNCC-Test/writeup.md` contains combined practice/test content and overlaps with `Can see, Can't have` and `Cake`; this final report lists unique solved challenges only.
- Remote services may not be available after the competition; proof images were generated from the recorded solve outputs stored in the repo writeups and flag artifacts.
- HexStrike MCP was offline during this packaging pass, so the report was assembled from local artifacts.
