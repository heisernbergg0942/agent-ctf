#!/usr/bin/env python3
"""Collect records from Fault Line challenge and attempt RSA-CRT fault attack."""
import re
import sys
import json
from math import gcd
from collections import defaultdict
from pwn import remote

HOST = '54.169.167.140'
PORT = 31463


def parse_records(text):
    """Parse records from a SPOOL block."""
    records = []
    for rec in re.findall(r'REC lane=(\d+) trace=([0-9A-F]+) seal=(0x[0-9a-f]+).*?echo=(0x[0-9a-f]+).*?neutron_hits=(\d+).*?harmonic=([A-Z]\d+)', text, re.DOTALL):
        lane = int(rec[0])
        trace = rec[1]
        seal = int(rec[2], 16)
        echo = int(rec[3], 16)
        neutron_hits = int(rec[4])
        harmonic = rec[5]
        records.append({
            'lane': lane,
            'trace': trace,
            'seal': seal,
            'echo': echo,
            'neutron_hits': neutron_hits,
            'harmonic': harmonic,
        })
    return records


def parse_lanes(text):
    """Parse lane table."""
    lanes = {}
    for m in re.findall(r'LANE\[(\d+)\] name=(\S+) bits=(\d+) e=(\d+) n=(\d+)', text):
        idx = int(m[0])
        lanes[idx] = {
            'name': m[1],
            'bits': int(m[2]),
            'e': int(m[3]),
            'n': int(m[4]),
        }
    return lanes


def main():
    r = remote(HOST, PORT)
    banner = r.recvuntil(b'FL$ ').decode()
    lanes = parse_lanes(banner)
    print(f'[+] Parsed {len(lanes)} lanes')

    # Save banner
    with open('/tmp/faultline_banner.txt', 'w') as f:
        f.write(banner)

    # Collect records for each lane
    all_records = []
    budget = 4200
    used = 0

    # First, collect pulse records for each lane
    for lane in sorted(lanes.keys()):
        r.sendline(f'pulse {lane}'.encode())
        resp = r.recvuntil(b'FL$ ').decode()
        recs = parse_records(resp)
        all_records.extend(recs)
        used += 1
        print(f'[+] pulse {lane}: got {len(recs)} records, used={used}')

    # Then siphon each lane multiple times
    siphons_per_lane = 50  # collect enough samples to exercise the full budget
    for lane in sorted(lanes.keys()):
        for _ in range(siphons_per_lane):
            r.sendline(f'siphon {lane}'.encode())
            resp = r.recvuntil(b'FL$ ').decode()
            recs = parse_records(resp)
            all_records.extend(recs)
            used += len(recs)
            if used >= budget - 100:
                break
        if used >= budget - 100:
            break

    print(f'[+] Total records: {len(all_records)}, used budget: {used}')

    # Save records
    with open('/tmp/faultline_records.json', 'w') as f:
        json.dump([{'lane': rec['lane'], 'trace': rec['trace'], 'seal': hex(rec['seal']), 'echo': hex(rec['echo']),
                    'neutron_hits': rec['neutron_hits'], 'harmonic': rec['harmonic']} for rec in all_records], f)

    # Attempt fault attack: group by (lane, trace) and compute pairwise gcds
    groups = defaultdict(list)
    for rec in all_records:
        groups[(rec['lane'], rec['trace'])].append(rec)

    factors = {}
    for (lane, trace), recs in groups.items():
        if len(recs) < 2:
            continue
        n = lanes[lane]['n']
        e = lanes[lane]['e']
        vals = [pow(rec['seal'], e, n) for rec in recs]
        for i in range(len(vals)):
            for j in range(i + 1, len(vals)):
                g = gcd(vals[i] - vals[j], n)
                if 1 < g < n:
                    factors[lane] = g
                    print(f'[+] FACTOR lane={lane} trace={trace}: {g.bit_length()} bits')
                    break
            if lane in factors:
                break

    # Also try simple Bellcore: for each record, compute gcd(seal^e - echo, n)
    for lane in sorted(lanes.keys()):
        n = lanes[lane]['n']
        e = lanes[lane]['e']
        for rec in all_records:
            if rec['lane'] != lane:
                continue
            v = pow(rec['seal'], e, n)
            g = gcd(v - rec['echo'], n)
            if 1 < g < n:
                factors[lane] = g
                print(f'[+] FACTOR (seal^e - echo) lane={lane}: {g.bit_length()} bits')
                break

    r.sendline(b'bye')
    r.close()


if __name__ == '__main__':
    main()
