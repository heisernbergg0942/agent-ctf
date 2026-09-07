#!/usr/bin/env python3
import sys
from pwn import *
from exploit import CMD_INTERN, CMD_ERASE, CMD_PRESS, CMD_PRINT, CMD_WRITE, CMD_VIEW, CMD_X, Session, recv_leak

CMDS = [CMD_INTERN, CMD_ERASE, CMD_PRESS, CMD_PRINT, CMD_WRITE, CMD_VIEW, CMD_X]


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

    for cmd in CMDS:
        send_cmd(cmd)
        try:
            data = p.recv(timeout=0.5)
        except Exception:
            data = b''
        if data:
            sess.count -= 1
            ks = sess.stream(len(data))
            sess.count += 1
            dec = bytes(a ^ b for a, b in zip(data, ks))
        else:
            dec = b''
        print(f'CMD {cmd:02x}: {dec}')
    p.close()

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv)>1 else '47.128.14.16:1342')
