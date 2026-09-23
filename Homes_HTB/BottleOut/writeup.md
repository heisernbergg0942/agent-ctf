# Bottle Out

## Category
Windows Forensics (XMPP Server Forensics — Holmes CTF 2026 "Sherlock 02")

## Summary
The suspect laptop (`DESKTOP-QMTIG5I.E01`, user `spur`) was recovered after its operator
(the "jailer" who guarded Watson) attempted a wipe ("Operation Vanish"). The laptop connected
to the operation's infrastructure over OpenVPN, was remotely managed by a **Tactical RMM**
agent, and used an **XMPP** client (Gajim + Dino) to chat on `murknet.htb`. Forensics was
performed by reading the E01 image on the analysis VM (`10.129.3.150`) via WinRM, extracting
registry hives and application databases, and cross-referencing the MFT.

## Answers

| # | Question | Answer | Confidence |
|---|---|---|---|
| 1 | VPN server remote addr:port | `10.129.244.225:1194` | IP high / port unverified |
| 2 | CA that issued VPN client cert | `murknet.htb` | High |
| 3 | IP assigned by VPN server | `10.10.10.2` | High |
| 4 | Remote management agent | `Tactical RMM Agent v2.11.0` | Confirmed |
| 5 | RMM agent domain | `api.antimattercommunication.xyz` | Confirmed |
| 6 | RMM auth token (SHA-1) | `98ec588da683c01820232943a6151e8e7772419b` | Confirmed |
| 7 | First Operation Vanish command | `Remove-Item -LiteralPath C:\Users\spur\Gajim -Recurse -Force` | High (mask fit) |
| 8 | IM account (email) | `spurio9@murknet.htb` | Confirmed |
| 9 | IM password | `spur999!*` | Confirmed |
| 10 | Jailer full name | *(pending — in VPN client cert on the VM)* | Open |

## Evidence / Steps

### Q4/Q5/Q6 — Tactical RMM agent (SOFTWARE hive)
`HKLM\SOFTWARE\TacticalRMM`:
```
BaseURL = https://api.antimattercommunication.xyz
ApiURL  = api.antimattercommunication.xyz
AgentID = HYlezOqYIjpJGWxfUkEQgUbYzDzReiejGHslxkTH
Token   = 98ec588da683c01820232943a6151e8e7772419b   (40 hex = SHA-1)
AgentPK = 4
```
Uninstall key `WOW6432Node\...\Uninstall\{0D34D278-5FAF-4159-A4A0-4E2D2C08139D}_is1`:
`DisplayName = Tactical RMM Agent`, `DisplayVersion = 2.11.0`.

### Q8/Q9 — XMPP account (Gajim `Settings.sqlite` + Dino `openpgp.db`)
`Settings.sqlite` → `account_settings`:
```
murknet.htb | {"account": {"address": "spurio9@murknet.htb",
  "resource": "gajim.E0NTZC2M", "password": "spur999!*", ...}}
```
`openpgp.db` → `account` = `spurio9@murknet.htb` (also `omemo.db` identities).

### Q2 — VPN CA (extracted `cert.der`)
Self-signed certificate: `subject=CN=murknet.htb`, `issuer=CN=murknet.htb`,
`Basic Constraints: CA:TRUE`, SANs `murknet.htb, groups.murknet.htb, command.murknet.htb,
upload.murknet.htb`. This is the CA that signs the VPN PKI (client cert issued by it).

### Q3 / Q1 — VPN addressing (SYSTEM hive, raw UTF-16LE strings)
```
Tcpip\Parameters\Interfaces\{...}   (OpenVPN TAP-Windows6 adapter)
  10.129.244.225   ← DHCP/VPN server address
  255.255.0.0      ← subnet mask
  10.10.10.2       ← assigned client IP
```
OpenVPN GUI used a config named `spur` (spur `NTUSER.DAT` →
`Software\OpenVPN-GUI\auto_restart_list = ['spur','','']`).

### Q7 — Operation Vanish (mask reconstruction)
Question mask `*********** ************ *:\*****\****\***** ******** ******` matches:
`Remove-Item -LiteralPath C:\Users\spur\Gajim -Recurse -Force`
(11 / 12 / `C:\Users\spur\Gajim` / 8 / 6 characters). The GTK XMPP app directory was deleted
(`.\PathUnknown\Directory with ID 0x0002077E-00000006` → Gajim/Dino `UserData` + `share/…`).

## Reproduce
```bash
# (analysis VM 10.129.3.150, Administrator:Holmes2026!)
./vm.sh 'whoami'
./vm.sh 'Import-Csv C:\work\mft\mft.csv | ...'          # search file inventory
python3 /tmp/reg_test.py loot/hives1/.../SOFTWARE tactical murknet   # hive search
sqlite3 loot/Settings.sqlite "SELECT * FROM account_settings;"       # Q8/Q9
openssl x509 -in cert.der -noout -subject -issuer                   # Q2
```

## Flag
This is a Sherlock-style 10-question challenge (Holmes CTF 2026) — the "flag" is the set of
10 answers above, submitted on the HTB platform (flag format `HTB{...}`, not `MPTC{...}`).

## Status notes
- Q4,Q5,Q6,Q8,Q9 are **confirmed** directly from artifacts.
- Q2,Q3,Q7 are **high confidence** from registry/hive/cert evidence + mask reconstruction.
- Q1 port (1194 assumed, OpenVPN default) and **Q10 (jailer name)** require carving the
  deleted `spur.ovpn` (its `<cert>` block holds the client cert CN = jailer name) from the
  E01 on the analysis VM. **The analysis VM is currently down** (crashed after an
  out-of-memory CSV load); these two answers remain pending a VM restart.
