"""Explore Hashstradamus game semantics."""
import re
import socket
import sys

HOST, PORT = '47.131.225.172', 15572


def connect():
    s = socket.create_connection((HOST, PORT), timeout=10)
    s.settimeout(5)
    buf = b''
    while b'forecast> ' not in buf:
        buf += s.recv(4096)
    return s


def cmd(s, c: bytes, marker=b'forecast> ', timeout=8.0) -> str:
    s.sendall(c + b'\n')
    buf = b''
    s.settimeout(timeout)
    end = __import__('time').time() + timeout
    while marker not in buf and __import__('time').time() < end:
        try:
            d = s.recv(8192)
        except socket.timeout:
            break
        if not d:
            break
        buf += d
    return buf.decode(errors='replace')


def show(s, label, c):
    out = cmd(s, c)
    print(f'--- {label} ({c.decode()!r}) ---')
    print(out.replace('\r', '').replace('\x1b[14;1H', '').replace('\x1b7', '').replace('\x1b8', ''))


def main():
    s = connect()
    show(s, 'STATUS1', b'STATUS')
    show(s, 'BULLETIN', b'BULLETIN')
    show(s, 'STATUS2', b'STATUS')
    # fresh round
    rid = 'b0b18c8e26789174231369e561f1fe59'  # from STATUS1
    show(s, 'NEWROUND', f'NEWROUND {rid}'.encode())
    show(s, 'STATUS3', b'STATUS')
    # commit zero digest then get bulletin
    out = cmd(s, b'STATUS')
    m = re.search(r'ROUND\s+([0-9a-f]{32})', out)
    rid = m.group(1)
    show(s, 'COMMIT', f'COMMIT {rid} 0000000000'.encode())
    show(s, 'BULLETIN', b'BULLETIN')
    show(s, 'STATUS4', b'STATUS')
    s.close()


if __name__ == '__main__':
    main()
