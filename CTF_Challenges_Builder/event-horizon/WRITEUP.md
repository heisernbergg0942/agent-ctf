# Event Horizon — local writeup

**Internal notes. Not for players.** The player-facing text is the short story in the CTFd challenge
description — story, goal, stop. Everything else lives here.

## What it is (30 seconds)

A TCP service that signs nothing useful, but **hands out its RSA CRT exponents one byte per round**
— interleaved, shuffled, and **with one byte of each half deliberately withheld**. Behind a hash
chain handshake, so every round needs the previous reply.

Recover the private key → decrypt `c` → flag.

There is no oracle, no padding bug, no fault attack. The whole challenge is: *you are given almost
all of `dp` and `dq`, fill in the holes and factor `n`.*

```
nc 0.tcp.ap.ngrok.io 27167        # current public endpoint (ephemeral, see Deployment)
flag: KTORM{3v3ry_byt3_c0st5_y0u_4_turn}
```

## The actual bug

For each half the service prints `dp` bytes except one. Naive fill-in is `256 × e` ≈ **16.8M**
candidates. The intended route is one line of algebra:

From `k·p = e·dp + k − 1`, `p` must be an integer, so `k | (e·dp + k − 1)`. Writing
`dp = base + x·2^8s` for the missing byte `x` at slot `s` turns that into a **linear congruence**

```
x·S ≡ −T  (mod k)      S = e·2^8s,  T = e·base + k − 1
```

which pins `x` modulo `k/gcd(S,k)` — usually **uniquely**, because `k` is often bigger than 256.
Sweep `k ∈ [1, e)`, take the candidate `p`, check `n % p == 0`. Measured: **2.3k–8k candidates,
0.01–0.3 s** — roughly 5,000× less work than brute force.

Same trick on `dq` gives `q` **independently**, so `p·q == n` is a real cross-check: a wrong `p`
cannot pair with the `q` from the other equation. A solver that gets both and they multiply
correctly has not got lucky.

## Intended solve

1. Play the chain: reply `sha256(state)` in hex, collect `(label, slot, byte)`, take the new state.
   The chain is locally verifiable (`state_{i+1} = sha256(state_i ‖ label ‖ slot)`), so you always
   know if you're in step.
2. Reassemble both halves; find the two withheld slots.
3. Solve the congruence for each half, factor `n`, rebuild `d`, decrypt.

`solve.py` does exactly this: `python3 solve.py <host> <port>` (or `--local`).
Total cost of an intended solve: **~7 s locally, ~50 s over ngrok** (round trips, not compute).

## Why it's built this way (the anti-AI part, honestly)

An agent's token spend is dominated by **turns × context** — the whole conversation is re-sent every
round — not by computation. So the lever is *mandatory sequential interaction*:

- **510 rounds** at 4096 bits (256 bytes per half, both halves, minus the two withheld).
- **Hash-chain handshake** → rounds cannot be batched or pipelined. This deliberately kills the
  trick that made `astral propagation` fast (there, pipelining took the oracle 4 → 306 q/s).
- **~48 KB of oracle output** that an in-context solver has to carry.

| solver | turns | rough tokens |
|---|---|---|
| plays it conversationally (a turn per round) | 510 | **~5–10M** |
| writes a client script on turn ~3 | ~10 | ~100–300k |
| writes the script straight away | 1–3 | ~20–50k |

**The honest limit:** a model that just writes the 40-line client beats it cheaply, and that is
correct — this is not "AI-proof". The cost lands on agents that solve it *conversationally*. The
real difficulty is spotting partial-key-exposure and reaching for the congruence instead of 16.8M
brute force. `ROUND_DELAY_MS` (default 0) adds server-side latency, which a human absorbs with
patience and a *polling* agent absorbs with tokens.

## Deployment (current state, 2026-09-17)

| piece | where |
|---|---|
| challenge service | `socat` on `0.0.0.0:13337`, `FLAG` from `flag.txt`, `BITS=4096` |
| public challenge | `nc 0.tcp.ap.ngrok.io 27167` (ngrok tcp tunnel `eh-chal`) |
| CTFd | gunicorn on `127.0.0.1:4000`, challenge **id 8** |
| public CTFd | `https://8abe-103-244-249-12.ngrok-free.app` (tunnel `eh-ctfd`) |
| player login | user `player`, password in `../PLAYER_LOGIN.txt` (mode 600, git-ignored) |

Restart commands, and the CTFd registration/re-flagging procedure, are in `../ctfd-deploy/CTFD.md`.

**These URLs are ephemeral.** The ngrok tier allows one agent at a time, so both tunnels run from a
single agent with `eh-ctfd`/`eh-chal` entries added to `~/.config/ngrok/ngrok.yml` (your `angkor`,
`cinekh`, `ctfd` entries and the authtoken are untouched; backup at `ngrok.yml.bak`). Every ngrok
restart changes both URLs — the tcp port already changed once (`22879` → `27167`). For real players
you want a reserved domain.

## What was verified (not assumed)

- Withheld-byte recovery unit-tested at **every byte position** (slots 0…63).
- `--local`, `socat` TCP, and the **public ngrok endpoint**: 510 rounds, both factors recovered
  independently, `p*q == n`, `pow(m, e, n) == c`, flag printed.
- CTFd: throwaway player logged in over the **public** URL, submitted the flag →
  `{"status": "correct"}`; a deliberately wrong flag was **rejected** (negative control); temp player
  and its solve rows deleted afterwards. The account `player` logs in and sees 8 challenges.

## Gotchas worth keeping

- **`CTFd/ctfd.db` is a live CTF, not scratch space.** My first setup run overwrote `ctf_name` /
  `ctf_description`. Both recovered and restored (`KTORM SLA Cafe` /
  `Ktorm Sla Cafe  web, crypto, pwn, forensics, reverse, and OSINT challenges.`). The script now
  writes branding **only when unset**. Full account in `../ctfd-deploy/CTFD.md`.
- **sqlite free pages can hold truncated fragments.** The first "recovery" gave `...web, cryp0`
  which was wrong; CTFd's rendered-page cache had the true string. Cross-check before writing back.
- **`pkill -f "<pattern>"` can kill your own shell** if the pattern appears in your own command line
  (`pkill -f "[n]grok"` died because the command contained `ngrok.yml`). Kill by name (`pkill -x`)
  or by pid.
- The `<title>CNCC 2026</title>` on the CTFd page comes from a **theme**, not `ctf_name`.
