"""Minimal ANSI-stripping client for Hashstradamus (interactive exploration)."""
import re
import socket
import sys

ANSI = re.compile(rb'\x1b\[[0-9;?]*[a-zA-Z]|\x1b[()][0-9A-B]|\x1b[=>]|\x1b[0-9]|\x1b8|\x1b7')


def clean(b: bytes) -> str:
    return ANSI.sub(b'', b).decode(errors='replace')


def recv_until(s: socket.socket, marker: bytes, timeout: float = 20.0) -> bytes:
    buf = b''
    s.settimeout(timeout)
    while marker not in buf:
        try:
            d = s.recv(4096)
        except socket.timeout:
            break
        if not d:
            break
        buf += d
    return buf


def main():
    s = socket.create_connection(('47.131.225.172', 15572), timeout=10)
    data = recv_until(s, b'forecast> ', 5)
    print('=== BANNER/INTRO ===')
    print(clean(data))
    # try a help command
    for cmd in [b'help\n', b'?\n']:
        s.sendall(cmd)
        out = recv_until(s, b'forecast> ', 5)
        print(f'=== after {cmd!r} ===')
        print(clean(out)[-2000:])
    s.close()


if __name__ == '__main__':
    main()
