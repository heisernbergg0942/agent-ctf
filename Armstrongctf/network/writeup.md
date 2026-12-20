# Beacon in the Dark

## Category
Network Forensics / OT custom protocol reassembly

## Summary
The anomalous traffic is a custom BMSP stream from the controller at `10.42.1.88:9200` to the facility workstation at `10.42.1.15:9200`. Type-3 BMSP messages carry twenty-byte plaintext chunks. Sorting unique chunks by their big-endian sequence number, rather than capture order, reconstructs the controller emergency runbook and its containment token.

## Steps
1. Passively inspect the capture and isolate UDP port `9200`; unrelated ARP, DHCP, mDNS, SSDP, NTP, and HTTP traffic is decoy noise.
2. Parse valid messages as `BMSP | 0x1337 | sequence_be16 | type | body_length | body`.
3. Keep valid type-3 records, deduplicate replayed sequence numbers, and sort the retained chunks by sequence number.
4. Concatenate the bodies and extract the `AJCCBC{...}` token from the reconstructed runbook.

## Reproduce
```bash
cd Armstrongctf/network
python3 -m py_compile solve.py
python3 solve.py beacon-in-the-dark.zip
```

## Flag
AJCCBC{un3ncrypt3d_s3ns0r_chunk_str34m-69513bd5ab12f45abee69696c162b6e9}
