# CNCC 2026 Verification Status

Date: 2026-06-28

This pass rechecked the workspace with a stricter rule: a challenge is only
`verified solved` when a local solver prints the flag, the binary is checked by
the solver, or the current folder contains enough evidence to reproduce the
decode. Plain `flag.txt` files are separated from fresh reruns.

## Verified solved by rerun

| Challenge | Category | Verification command | Result |
|---|---:|---|---|
| AquaraPhotoBomb | Crypto | `python3 Crypto/AquaraPhotoBomb/solve.py` | Solver wrote XOR images and printed `MPTC{n0nc3_r3u53_xor_b0th_ph0t0s_4nd_5ee_th3_4p54r4}` |
| CurveCollapse | Crypto | `python3 Crypto/CurveCollapse/solve.py` | Solver recovered `k1`, `k2`, `secret`, and printed `MPTC{my_fri3nd_15_n0t_4_g3n1u5}` |
| SenpaiNoticeMe | PWN | `python3 PWN/SenpaiNoticeMe/solve.py PWN/SenpaiNoticeMe/senpai` | Solver printed `MPTC{n0t1c3d_m3_f1n4lly!!}` |
| Deathnote | REV | `python3 ReverseEnginner/Deathnote/solve.py ReverseEnginner/Deathnote/death_note` | Solver printed `MPTC{4ll_4cc0rd1ng_t0_k3ik4ku}` and `binary verification: ok` |
| NerverGonna | REV | `python3 ReverseEnginner/NerverGonna/solve.py` | Solver printed `MPTC{n3v3r_g0nn4_g1v3_y0u_up}` |
| Stonks | REV | `python3 ReverseEnginner/Stonks/solve.py ReverseEnginner/Stonks/portfolio` | Solver printed `MPTC{d1am0nd_h4nds_2_th3_m00n}` |
| Ghost_Command_level2 | Team Work | `python3 Team_Work/Ghost_Command_level2/solve.py` | Solver printed `MPTC{more_obfucated_with_khmaoch_cute_is_cool_right?}` |
| TakeumFinancialTicket | Team Work | `python3 Team_Work/TakeumFinancialTicket/solve.py` | Recreated from embedded fragments/key/permutation and printed `MPTC{7h15_15_n07_7h3_l457_b055_ch4ll3ng3_533_y0u_n3x7_71m3_g00d_luck!}` |

## Syntax-checked solvers

These scripts compile, but I did not count the remote-only ones as freshly
verified because the live service, token, or remote flag state was not
available during this pass.

```text
python3 -m py_compile \
  Crypto/AquaraPhotoBomb/solve.py \
  Crypto/CurveCollapse/solve.py \
  PWN/SenpaiNoticeMe/solve.py \
  ReverseEnginner/Deathnote/solve.py \
  ReverseEnginner/NerverGonna/solve.py \
  ReverseEnginner/Stonks/solve.py \
  Team_Work/Ghost_Command_level2/solve.py \
  Team_Work/TakeumFinancialTicket/solve.py \
  PWN/OfftheRecord/solve.py \
  PWN/Speedrun/solve.py \
  PWN/Claw/solve.py \
  Web/Chall/NOSQL-INjection/solve.py \
  Web/Chall/MCP/Exploit.py \
  Web/Chall/TaklTOme/react2shell.py
```

Result: compile checks passed for the existing paths.

## Artifact or writeup evidence only

| Challenge | Status | Evidence | Note |
|---|---:|---|---|
| DESRemix | artifact-verified | `Crypto/DESRemix/flag.txt`, `writeup.md` | No original challenge file or solve script in folder. |
| TwinPolaroids | artifact/writeup verified | `Crypto/TwinPolaroids/flag.txt`, `writeup.md` | Existing flag is `MPTC{c0pp3rSm1th_m33ts_h4St4d_4t_4ngk0r_W4t}`. |
| ZaWarudo | artifact/writeup verified | `ReverseEnginner/ZaWarudo/flag.txt`, `writeup.md` | No fresh solver rerun in this pass. |
| TaklTOme | artifact/writeup verified | `Web/Chall/TaklTOme/flag.txt`, `react2shell.py`, `writeup.md` | Remote/live exploit was not rerun. |
| PressF | remote proof stale | `PWN/PressF/flag.txt`, exploit scripts, `writeup.md` | Looks solved, but current verification was not against the live service. |
| OfftheRecord | remote proof stale | `PWN/OfftheRecord/Real.txt`, `solve.py`, `writeup.md` | `flag.txt` is only local test data; `Real.txt` contains the real submitted-looking flag. |
| Speedrun | remote proof stale | `PWN/Speedrun/writeup.md`, `solve.py` | `flag.txt` is local test data; real flag appears in writeup output. |
| Claw | script/writeup only | `PWN/Claw/solve.py`, `writeup.md` | Compiles, but was not rerun against remote in this pass. |
| NOSQL-INjection | writeup only now | `Web/Chall/NOSQL-INjection/writeup.md`, `solve.py` | Solver currently fails without a fresh CTFd authorization/session state. |

## Partial or not solved

| Challenge/folder | Current state | What blocked verification |
|---|---|---|
| Crypto/MomSaidWeHaveAESAtHome | partial | Has `aes.py` and `output.txt`; 4-byte key recovery from `key_hint` was modeled with Z3 but timed out as `unknown`. No flag candidate yet. |
| PWN/Trojanhouse | partial/stale | Binary is present but not executable (`664`); only Docker local test flag was found. No solve/writeup/real flag. |
| `PWN/PRISON BREAK\n` | partial/stale | Directory name has a trailing newline; binary is present but not executable (`664`); only Docker local test flag was found. |
| Web/Chall/MCP | partial | Has `Exploit.py` and notes, but no final flag/writeup; local MCP server was unavailable. |
| Web/Chall/MyAssistant | not solved | Empty folder. |
| Web/Chall/My_assistaint | not solved | Empty folder. |
| Web/Chall/AngryEmployee | not solved from disk | Empty folder, no current artifacts to verify. |
| Forensice/Chall/Stregoth | not solved | Empty folder. |
| Forensice/Chall/file_flusp | not solved | Empty folder. |
| Forensice/Chall/tele_image | not solved | Empty folder. |
| Team_Work/AskUsOutTonight | not solved | Empty folder. |
| Team_Work/Doctor | not solved | Empty folder. |
| Team_Work/phets.as | not solved | Empty folder. |

## Notes for the next round

- Do the low-hanging triage first in every partial folder: `file`, `strings`,
  `checksec`, `binwalk`, `rg -a 'MPTC\\{'`, metadata, hidden files, and archives.
- Fix the newline-tailed `PWN/PRISON BREAK\n` path only if we decide to clean
  repository naming; for now, keep the original path because it is real state.
- For live web/PWN solves, capture exact request/response or exploit output
  immediately after the service returns the flag. Remote flags and CTFd sessions
  are the easiest proof to lose.
