#!/usr/bin/env python3
"""Domain Expansion — protocol client and objective-driven maze bot."""
import argparse
import re
import socket
import sys
from collections import deque

KEY1, KEY2 = 0x44, 0x58
CRC_INIT, CRC_POLY = 0xA7, 0x31
MUL0, XORA = 0x045D9F3B, 0xD06A1A5E
LCG_MUL, LCG_ADD, SHIFT = 0x41C64E6D, 0x3039, 24
MASK = 0xFFFFFFFF
MAZE_W, MAZE_H = 52, 24
MAZE_OFF = 108
DOMAIN_N = 256
DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # (dy, dx): up, down, left, right
REV = [1, 0, 3, 2]
WALKABLE = set(".SIK>H@")
FLAG_RE = re.compile(rb"(MPTC\{[^}]+\}|CNCC\{[^}]+\}|flag\{[^}]+\})", re.I)


def wrap(v):
    return v % DOMAIN_N


def crc8(data, init=CRC_INIT):
    al = init & 0xFF
    for b in data:
        al ^= b
        for _ in range(8):
            al = ((al << 1) ^ CRC_POLY) & 0xFF if (al & 0x80) else (al << 1) & 0xFF
    return al


def keystream(sid, typ, n):
    seed = ((sid * MUL0) ^ XORA ^ (typ << SHIFT)) & MASK
    out = bytearray()
    for _ in range(n):
        seed = (seed * LCG_MUL + LCG_ADD) & MASK
        out.append((seed >> 16) & 0xFF)
    return bytes(out)


class Client:
    def __init__(self, host, port):
        self.s = socket.create_connection((host, port), timeout=15)
        self.s.settimeout(15)
        self.send_sid = 0

    def send(self, typ, payload=b""):
        n = len(payload)
        sid = self.send_sid
        crc = crc8(bytes([sid, typ, n & 0xFF, (n >> 8) & 0xFF]) + payload)
        hdr = bytes([KEY1, KEY2, sid, typ, n & 0xFF, (n >> 8) & 0xFF, crc])
        enc = bytes(x ^ y for x, y in zip(payload, keystream(sid, typ, n)))
        self.s.sendall(hdr + enc)
        self.send_sid = (self.send_sid + 1) & 0xFF

    def recv_exact(self, n):
        buf = b""
        while len(buf) < n:
            c = self.s.recv(n - len(buf))
            if not c:
                raise EOFError("closed")
            buf += c
        return buf

    def recv(self):
        h = self.recv_exact(7)
        assert h[0] == KEY1 and h[1] == KEY2, f"magic {h[:2].hex()}"
        sid, typ = h[2], h[3]
        n = h[4] | (h[5] << 8)
        p = bytes(x ^ y for x, y in zip(self.recv_exact(n), keystream(sid, typ, n)))
        assert crc8(bytes([sid, typ, n & 0xFF, (n >> 8) & 0xFF]) + p) == h[6]
        return typ, p


def msg_of(p):
    return p[12:MAZE_OFF].split(b"\0")[0].decode("latin1", "replace")


class Game:
    def __init__(self, host, port):
        self.c = Client(host, port)
        self.c.send(1)
        _, p = self.c.recv()
        self.last_payload = p
        self.world = {}
        self.ignored = set()
        self.blocked = set()
        self._ingest(p)

    def _ingest(self, p):
        self.X = p[1]
        self.Y = p[2]
        self.layer = p[0]
        self.health = p[3]
        self.keys = p[4]
        self.total = p[5]
        self.used = p[6]
        self.score = p[7] | (p[8] << 8)
        self.time = p[9] | (p[10] << 8)
        self.status = p[11]
        self.msg = msg_of(p)
        self.last_payload = p
        g = [list(p[MAZE_OFF + r * MAZE_W:MAZE_OFF + (r + 1) * MAZE_W].decode("latin1"))
             for r in range(MAZE_H)]
        for r in range(MAZE_H):
            for c in range(MAZE_W):
                key = (self.layer, wrap(self.X + c - 26), wrap(self.Y + r - 12))
                if key not in self.blocked:
                    self.world[key] = "." if g[r][c] == "@" else g[r][c]
        self.world[(self.layer, self.X, self.Y)] = "."

    def move(self, d):
        self.c.send(3, bytes([d]))
        _, p = self.c.recv()
        self._ingest(p)
        return self.status == 0, self.msg

    def use(self, typ):
        self.c.send(typ)
        _, p = self.c.recv()
        self._ingest(p)
        return self.msg


def dir_between(a, b):
    for di, (dy, dx) in enumerate(DIRS):
        if (a[0] + dx, a[1] + dy) == b:
            return di
    return None


def flag_from(data):
    if isinstance(data, str):
        data = data.encode()
    m = FLAG_RE.search(data)
    return m.group(1).decode() if m else None


def ch_at(g, pos):
    pos = (wrap(pos[0]), wrap(pos[1]))
    if (g.layer, pos[0], pos[1]) in g.blocked:
        return "#"
    return g.world.get((g.layer, pos[0], pos[1]))


def is_walkable(ch):
    return ch in WALKABLE


def neighbors(pos):
    x, y = pos
    for d, (dy, dx) in enumerate(DIRS):
        yield d, (wrap(x + dx), wrap(y + dy))


def bfs_path(g, goals):
    start = (g.X, g.Y)
    q = deque([start])
    parent = {start: None}
    while q:
        cur = q.popleft()
        if cur in goals and cur != start:
            goal = cur
            path = []
            while parent[cur] is not None:
                prev, d = parent[cur]
                path.append(d)
                cur = prev
            return list(reversed(path)), goal
        for d, nb in neighbors(cur):
            if nb in parent:
                continue
            if is_walkable(ch_at(g, nb)):
                parent[nb] = (cur, d)
                q.append(nb)
    return None


def cells_with(g, chars):
    return {
        (x, y)
        for (layer, x, y), ch in g.world.items()
        if layer == g.layer and ch in chars and (layer, x, y, ch) not in g.ignored
    }


def frontier_targets(g):
    targets = {}
    for (layer, x, y), ch in g.world.items():
        if layer != g.layer or not is_walkable(ch):
            continue
        for d, nb in neighbors((x, y)):
            if (g.layer, nb[0], nb[1]) not in g.world:
                targets[(x, y)] = d
                break
    return targets


def follow(g, path, step_counter):
    for d in path:
        old = (g.layer, g.X, g.Y)
        ok, msg = g.move(d)
        step_counter[0] += 1
        flag = flag_from(g.last_payload) or flag_from(msg)
        if flag:
            return flag
        if not ok:
            layer, x, y = old
            dy, dx = DIRS[d]
            g.blocked.add((layer, wrap(x + dx), wrap(y + dy)))
            g.world[(layer, wrap(x + dx), wrap(y + dy))] = "#"
            return None
        if step_counter[0] % 500 == 0:
            print(
                f"[*] steps={step_counter[0]} layer={g.layer} "
                f"keys={g.keys}/{g.total} pos=({g.X},{g.Y}) msg={g.msg!r}",
                flush=True,
            )
    return None


def solve_maze(g, max_steps=200000):
    steps = [0]
    seen_states = set()
    while steps[0] < max_steps:
        flag = flag_from(g.last_payload) or flag_from(g.msg)
        if flag:
            return flag

        pos = (g.X, g.Y)
        here = ch_at(g, pos)
        if here == "H" or "altar" in g.msg.lower() or "hub" in g.msg.lower():
            msg = g.use(4)
            steps[0] += 1
            flag = flag_from(g.last_payload) or flag_from(msg)
            if flag:
                return flag

        priorities = ["K", "H", ">"] if g.keys < g.total else ["H", ">", "K"]
        moved = False
        for chars in priorities:
            goals = cells_with(g, chars)
            result = bfs_path(g, goals)
            if result:
                path, goal = result
                print(
                    f"[*] target={chars!r} goal={goal} dist={len(path)} layer={g.layer} "
                    f"keys={g.keys}/{g.total} pos=({g.X},{g.Y})",
                    flush=True,
                )
                flag = follow(g, path, steps)
                if flag:
                    return flag
                if chars in "KI":
                    g.ignored.add((g.layer, goal[0], goal[1], chars))
                    g.world[(g.layer, goal[0], goal[1])] = "."
                moved = True
                break
        if moved:
            continue

        frontiers = frontier_targets(g)
        d = frontiers.get((g.X, g.Y))
        if d is not None:
            old = (g.layer, g.X, g.Y)
            ok, _ = g.move(d)
            steps[0] += 1
            flag = flag_from(g.last_payload) or flag_from(g.msg)
            if flag:
                return flag
            if not ok:
                _, x, y = old
                dy, dx = DIRS[d]
                g.blocked.add((g.layer, wrap(x + dx), wrap(y + dy)))
                g.world[(g.layer, wrap(x + dx), wrap(y + dy))] = "#"
            continue

        result = bfs_path(g, set(frontiers))
        if result:
            path, _ = result
            flag = follow(g, path, steps)
            if flag:
                return flag
            d = frontiers.get((g.X, g.Y))
            if d is not None:
                old = (g.layer, g.X, g.Y)
                ok, _ = g.move(d)
                steps[0] += 1
                flag = flag_from(g.last_payload) or flag_from(g.msg)
                if flag:
                    return flag
                if not ok:
                    _, x, y = old
                    dy, dx = DIRS[d]
                    g.blocked.add((g.layer, wrap(x + dx), wrap(y + dy)))
                    g.world[(g.layer, wrap(x + dx), wrap(y + dy))] = "#"
            continue

        state = (g.layer, g.X, g.Y, g.keys, len(g.world))
        if state in seen_states:
            raise RuntimeError(f"stuck at {state} msg={g.msg!r}")
        seen_states.add(state)
        msg = g.use(4)
        steps[0] += 1
        flag = flag_from(g.last_payload) or flag_from(msg)
        if flag:
            return flag

    raise RuntimeError(f"step limit hit at layer={g.layer} pos=({g.X},{g.Y}) msg={g.msg!r}")


def solve_dfs(g, max_steps=200000):
    tried = set()
    backtrack = []
    steps = 0
    found = set()

    while steps < max_steps:
        flag = flag_from(g.last_payload) or flag_from(g.msg)
        if flag:
            return flag

        for (layer, x, y), ch in g.world.items():
            if layer == g.layer and ch in "K>H" and (layer, x, y, ch) not in found:
                found.add((layer, x, y, ch))
                print(f"[*] sighted {ch!r} at layer={layer} pos=({x},{y})", flush=True)

        here = ch_at(g, (g.X, g.Y))
        if here in "H>" or "altar" in g.msg.lower() or "hub" in g.msg.lower():
            msg = g.use(4)
            steps += 1
            flag = flag_from(g.last_payload) or flag_from(msg)
            if flag:
                return flag

        candidates = []
        for d, nb in neighbors((g.X, g.Y)):
            edge = (g.layer, g.X, g.Y, d)
            if edge in tried:
                continue
            ch = ch_at(g, nb)
            if ch in "KH>":
                score = 0
            elif ch is None:
                score = 2
            elif ch == "I":
                score = 3
            elif ch == "#":
                score = 9
            else:
                score = 1
            candidates.append((score, d, nb, ch or "?"))

        if candidates:
            _, d, nb, ch = min(candidates)
            tried.add((g.layer, g.X, g.Y, d))
            old = (g.layer, g.X, g.Y)
            old_keys, old_layer = g.keys, g.layer
            ok, msg = g.move(d)
            steps += 1
            flag = flag_from(g.last_payload) or flag_from(msg)
            if flag:
                return flag
            if ok:
                backtrack.append(REV[d])
                tried.add((g.layer, g.X, g.Y, REV[d]))
                if steps % 250 == 0 or ch in "KH>" or g.keys != old_keys or g.layer != old_layer:
                    print(
                        f"[*] dfs steps={steps} layer={g.layer} keys={g.keys}/{g.total} "
                        f"health={g.last_payload[3]} pos=({g.X},{g.Y}) cell={ch!r} msg={g.msg!r}",
                        flush=True,
                    )
            else:
                layer, x, y = old
                dy, dx = DIRS[d]
                g.blocked.add((layer, wrap(x + dx), wrap(y + dy)))
                g.world[(layer, wrap(x + dx), wrap(y + dy))] = "#"
                if g.last_payload[3] <= 1:
                    raise RuntimeError(f"health low after refused move at layer={g.layer} pos=({g.X},{g.Y}) msg={g.msg!r}")
            continue

        if not backtrack:
            raise RuntimeError(f"dfs exhausted at layer={g.layer} pos=({g.X},{g.Y}) msg={g.msg!r}")
        d = backtrack.pop()
        old = (g.layer, g.X, g.Y)
        tried.add((g.layer, g.X, g.Y, d))
        ok, msg = g.move(d)
        steps += 1
        flag = flag_from(g.last_payload) or flag_from(msg)
        if flag:
            return flag
        if not ok:
            layer, x, y = old
            dy, dx = DIRS[d]
            g.blocked.add((layer, wrap(x + dx), wrap(y + dy)))
            g.world[(layer, wrap(x + dx), wrap(y + dy))] = "#"

    raise RuntimeError(f"dfs step limit hit at layer={g.layer} pos=({g.X},{g.Y}) msg={g.msg!r}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("host")
    ap.add_argument("port", type=int)
    args = ap.parse_args()

    g = Game(args.host, args.port)
    print(f"[*] layer={g.layer} keys={g.keys}/{g.total} pos=({g.X},{g.Y}) msg={g.msg!r}", flush=True)
    flag = solve_dfs(g)
    print(f"[+] FLAG: {flag}")
    with open("flag.txt", "w") as f:
        f.write(flag + "\n")


if __name__ == "__main__":
    sys.exit(main())
