# Machine Room: Directory Services

## Category
Cloud — Advanced+

## Summary
The Directorate's legacy "directory" — a NetWare-era identity store it never
migrated off — is exposed through a cloud relay. The intended chain is a cloud
foothold that ends at a **protected store** (AWS Secrets Manager), and the
"clearance" is a secret.

The foothold is a "WARDEN Link Inspector" (`/inspect`) on the relay host whose
egress policy only allows `http://updates.warden.internal:80`; that mirror
exposes an open redirect `/trusted/redirect?target=<url>` (307) which is followed
verbatim, reaching the AWS instance metadata service. An IMDSv2 token (obtained
with a `PUT`, method preserved across the 307) then yields the instance role's
credentials (`govware-f1-foothold-pro-InspectorRole`).

The role's inline policy `read-diagnostic-clearance` grants
`secretsmanager:GetSecretValue` on
`...:secret:warden/relay/diagnostic-clearance-wEm9gT`. That ARN carries the
Secrets Manager **random 6-char suffix**, so addressing the secret *by its full
name/ARN* fails — the trick is to address it **by prefix** (the bare name
`warden/relay/diagnostic-clearance`, without the suffix), which is exactly the
"how many ways there are to read it" / "by prefix, not by name" hint. The secret
value is the clearance.

## Steps
1. From the continuity panel's `/clock` `peer`, take the relay host
   (`ec2-44-250-146-84`). Its `/inspect` fetches only `updates.warden.internal:80`.
2. Discover the mirror's open redirect: `GET /trusted/status` →
   `{"relocator":"/trusted/redirect?target=<url>","redirect_status":307}`.
3. SSRF via the redirect to IMDSv2:
   `PUT /latest/api/token` (`X-aws-ec2-metadata-token-ttl-seconds: 21600`), then
   `GET /latest/meta-data/iam/security-credentials/` → the InspectorRole.
4. Enumerate the role's inline policies (`iam:ListRolePolicies`/`GetRolePolicy`):
   `read-diagnostic-clearance` →
   `secretsmanager:GetSecretValue` on
   `arn:aws:secretsmanager:us-west-2:250276075451:secret:warden/relay/diagnostic-clearance-wEm9gT`.
5. `secretsmanager:ListSecrets` returns the secret by its **bare name**
   `warden/relay/diagnostic-clearance` (no random suffix). Reading it by the bare
   name — not the suffixed ARN — succeeds.

## Reproduce
```bash
python3 SCC_CTF/FinalRound/Cloud/DirectoryServices/solve.py \
  --foothold ec2-44-250-146-84.us-west-2.compute.amazonaws.com
```

The solver performs the SSRF→IMDSv2→IAM→Secrets chain and prints the clearance.

## Flag
```
flag{f00th0ld_pr0_4c396aeac6}
```

## Notes
- The `derive-endpoint` (`h30zb6ck0l.execute-api.../flag`, beat `F_NDS`) returns a
  *different*, 16-hex-stamp value (`flag{by_pr3f1x_n0t_by_n4m3_pr0_0d4e...}`) —
  that is the continuity-scoring derivation, **not** the challenge flag. Every
  hardcoded challenge flag in this round is **10-hex**; the derivation service is
  a decoy for this objective.
- "By prefix, not by name": the IAM resource names the secret with its random
  suffix, but Secrets Manager accepts the suffix-less name (prefix match).
