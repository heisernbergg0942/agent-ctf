# Loose Ends

## Category
Forensics (Network / PCAP)

## Summary
The capture shows a finance workstation (`10.13.37.2`) cloning the internal
`payflow-core.git` repository over the git smart HTTP protocol from
`10.13.37.1:8080`. A previous commit ("ci: wire up staging deploy env") had
accidentally committed `deploy/.env.staging`, which contains the settlement
HMAC **signing key**. That key is what the attacker pulled out and used to forge
the unauthorized partner payout. The flag *is* the signing key.

## Steps

1. **Triage** — `tshark -r loose_ends.pcap -q -z io,phs` shows most traffic is
   decoy/noise (DNS, NTP, SSDP, mDNS, ICMP, and TLS to many unrelated public
   IPs) designed to hide the real exfiltration. The one meaningful flow is the
   local HTTP session `10.13.37.2:51810 -> 10.13.37.1:8080`.

2. **Spot the git clone** — that flow is a git smart-protocol exchange:
   ```
   GET  /payflow-core.git/info/refs?service=git-upload-pack
   POST /payflow-core.git/git-upload-pack
   ```
   The `POST` response carries the packed repository objects.

3. **Reassemble the packfile** — the response is pkt-line framed with
   `side-band-64k`. Parse each pkt-line and concatenate the `0x01` (pack-data)
   sideband payloads to reconstruct the `PACK` stream.

4. **Unpack** — `git index-pack` the reconstructed pack, then dump every blob.

5. **Find the secret** — blob `deploy/.env.staging` contains:
   ```
   SETTLEMENT_API=https://swift-gw.internal.meridian-capital.example
   SETTLEMENT_SIGNING_KEY=SkillBit{a65100815115201cd380c11c1276d3bc}
   LOG_LEVEL=info
   ```

Git history of the repo:
```
init: payflow-core service scaffold
feat: settlement router + partner beneficiary table
ci: wire up staging deploy env          <- .env.staging committed here
ci: stop tracking secrets, source from vault   (HEAD)
```

## Reproduce
```bash
cd MetaCTF/LooseEnds
python3 solve.py
# or manually:
tshark -r loose_ends.pcap --export-objects http,./out
# reassemble the sideband pack from git-upload-pack, then:
git index-pack pack.pack && git cat-file --batch-all-objects --batch-check | grep blob
```

## Flag
SkillBit{a65100815115201cd380c11c1276d3bc}
