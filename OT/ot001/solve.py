#!/usr/bin/env python3
"""OT#001 WTP-1 Dosing Station - Modbus TCP recon/solve"""
import socket, struct, sys, time

HOST = "169.58.126.107"
PORT = 6000
UNIT = 1

def mbap(tid, pdu):
    return struct.pack(">HHHB", tid, 0, len(pdu) + 1, UNIT) + pdu

def recv_exact(s, n):
    b = b""
    while len(b) < n:
        c = s.recv(n - len(b))
        if not c:
            raise EOFError("closed")
        b += c
    return b

def transact(s, tid, pdu, timeout=4):
    s.settimeout(timeout)
    s.sendall(mbap(tid, pdu))
    hdr = recv_exact(s, 7)
    t, proto, ln, unit = struct.unpack(">HHHB", hdr)
    body = recv_exact(s, ln - 1)
    return t, unit, body

def read_regs(s, tid, fc, addr, count):
    pdu = struct.pack(">BHH", fc, addr, count)
    t, u, body = transact(s, tid, pdu)
    if body[0] & 0x80:
        raise RuntimeError("exc %d fc=%d addr=%d" % (body[1], fc, addr))
    n = body[1]
    vals = struct.unpack(">" + "H" * (n // 2), body[2:2 + n])
    return vals

def read_bits(s, tid, fc, addr, count):
    pdu = struct.pack(">BHH", fc, addr, count)
    t, u, body = transact(s, tid, pdu)
    if body[0] & 0x80:
        raise RuntimeError("exc %d fc=%d addr=%d" % (body[1], fc, addr))
    n = body[1]
    data = body[2:2 + n]
    bits = []
    for i in range(count):
        bits.append((data[i // 8] >> (i % 8)) & 1)
    return bits

def write_reg(s, tid, addr, val):
    pdu = struct.pack(">BHH", 6, addr, val & 0xFFFF)
    t, u, body = transact(s, tid, pdu)
    return body

def write_coil(s, tid, addr, val):
    pdu = struct.pack(">BHH", 5, addr, 0xFF00 if val else 0x0000)
    t, u, body = transact(s, tid, pdu)
    return body

def scan(host, port, unit):
    s = socket.create_connection((host, port), timeout=5)
    tid = 1
    print("[*] connected")
    for fc, name, maxc in ((3, "HOLDING", 125), (4, "INPUT", 125)):
        print("\n=== %s REGISTERS (fc%d) ===" % (name, fc))
        addr = 0
        while addr < 512:
            try:
                vals = read_regs(s, tid, fc, addr, maxc); tid += 1
                # print nonzero / all in compact form
                nz = [(addr + i, v) for i, v in enumerate(vals) if v != 0]
                if nz:
                    print("  [%4d..%4d] " % (addr, addr + len(vals) - 1) + " ".join("%d=%d" % x for x in nz))
                else:
                    print("  [%4d..%4d] all zero" % (addr, addr + len(vals) - 1))
                addr += maxc
            except RuntimeError as e:
                print("  [%4d] %s" % (addr, e))
                addr += 1
            except Exception as e:
                print("  [%4d] ERR %s" % (addr, e))
                break
        # trim trailing all-zero continuing
    for fc, name in ((1, "COILS"), (2, "DISCRETE INPUTS")):
        print("\n=== %s (fc%d) ===" % (name, fc))
        addr = 0
        while addr < 256:
            try:
                bits = read_bits(s, tid, fc, addr, 64); tid += 1
                nz = [(addr + i, b) for i, b in enumerate(bits) if b]
                if nz:
                    print("  [%4d..%4d] ON:" % (addr, addr + 63) + " ".join(str(x[0]) for x in nz))
                else:
                    print("  [%4d..%4d] all off" % (addr, addr + 63))
                addr += 64
            except RuntimeError as e:
                print("  [%4d] %s" % (addr, e))
                addr += 1
            except Exception as e:
                print("  [%4d] ERR %s" % (addr, e))
                break
    s.close()

if __name__ == "__main__":
    scan(HOST, PORT, UNIT)
