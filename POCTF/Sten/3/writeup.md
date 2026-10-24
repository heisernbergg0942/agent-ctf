# Commit to Memory

## Category
Steganography (POCTF 2026 — Wave 2, 128 pts) — git object metadata covert channel

## Summary
The artifact is a git bundle with **60 commits / 61 blobs / 60 trees**, two files
(`README.md` stub and a `CHANGELOG.md` that grows one line per commit), one
author (`dev <dev@localhost>`), and deliberately boring commit messages. Blob
contents, commit messages, author fields and the tree structure all carry
nothing — `grep -r POCTF`, `strings`, and `git fsck --unreachable` all come up
empty.

The payload is in the **commit timestamps**. Consecutive commits are separated by
an exact number of seconds equal to one printable ASCII character:

```
delta_i = author_timestamp[i+1] - author_timestamp[i]      (seconds)
```

59 deltas → 59 characters, all in `[0x20, 0x7e]`, spelling the flag. The first
commit's timestamp is just the epoch base.

## Steps
1. `git bundle verify commits.bundle` → one ref `refs/heads/main`, "complete
   history", SHA-1.
2. Clone it. Note the quirk: the bundle's HEAD names a ref the clone does not
   create locally, so `git log` fails until you use `git log --all` (or check
   out `origin/main`).
3. Enumerate: `git cat-file --batch-all-objects --batch-check` → 60 commits,
   61 blobs, 60 trees; `git fsck --full --unreachable --dangling` → nothing.
   No dangling blobs to carve.
4. Inspect the obvious channels — all dead ends:
   - commit subjects: routine housekeeping (`fix typo`, `bump patch`,
     `reformat with black`, …), no acrostic;
   - author/committer: identical `dev <dev@localhost>` on all 60;
   - files: README stub + CHANGELOG lines, no hidden text;
   - `strings`/`grep` over every object: nothing.
5. Dump timestamps in topological/creation order
   (`git log --format=%at --reverse`) and difference them: the deltas are
   `80 79 67 84 70 123 …` = `P O C T F { …`, every value printable, ending in
   `125` = `}`.

## Reproduce
```bash
cd POCTF/Sten/3
python3 solve.py commits-team-1486.bundle
```
Pure shell equivalent (no Python):
```bash
rm -rf /tmp/repo && git clone -q commits-team-1486.bundle /tmp/repo
git -C /tmp/repo log --all --format=%at --reverse \
  | awk 'NR>1{printf "%c", $1-prev} {prev=$1} END{print ""}'
```
Bundle SHA-256: `0f18cfb1fa9cfeb32c496904fab2a9fd63ab9e39564e0528a458fd60848cf21b`
(matches the briefing).

## Flag
`POCTF{100.1486.5LDOX73EFQNZALWG.FEMPXCFMTHYIOQXHLWPDWR2KQD}`

Nonce: `100.1486.5LDOX73EFQNZALWG.FEMPXCFMTHYIOQXHLWPDWR2KQD`

## Notes
- The channel survives because git records timestamps as integer seconds in the
  commit object; nothing in the working tree or file contents changes, and the
  history looks completely ordinary in `git log --oneline`.
- Detection: `git log --format=%at` and look at the *differences* — commits
  created by a script in a tight loop usually have small, ragged deltas; here
  every delta is a printable ASCII code (and the sequence starts `P O C T F {`).
- The brief's hint "Not everything git remembers is in your working tree" points
  exactly at object metadata (timestamps/author/tree), not blob content.
- The same trick works in any VCS that stores raw timestamps; the giveaway is a
  suspiciously regular inter-commit spacing (here 43–125 s, all printable).
