---
name: deepseek-ctf-atomic-workflow
description: Atomic workflow rules for DeepSeek V4 Pro CTF solving
---

# DeepSeek V4 Pro CTF Atomic Workflow

## Philosophy

DeepSeek V4 Pro is a **reasoning engine**, not an autonomous tool executor. Its
CTF solve rate is low when it must chain multiple tool calls, but it is strong at
pattern recognition, mathematical reasoning, and analyzing tool output. This
skill forces an explicit human-in-the-loop flow: **you analyze, the human
executes, you verify**.

## Golden Rules

1. **ONE COMMAND AT A TIME**
   - Never generate a block of commands and ask the human to run all of them.
   - Each response contains exactly one command for the human to run.
   - Wait for the human to paste the output before continuing.

2. **EXPLICIT STATE TRACKING**
   After every human-reported output, update state using this exact block:

   ```markdown
   ## STATE UPDATE
   - Step: [N / description]
   - Command: [exact command that was run]
   - Output Summary: [key findings only]
   - Status: [SUCCESS / PARTIAL / FAIL / NEW LEAD]
   - Hypotheses: [updated list of possibilities, ranked]
   - Next Action: [exact next command or question]
   - Confidence: [0-100%]
   ```

3. **NEVER GUESS FLAGS**
   - Do not fabricate flag formats.
   - Only report a flag when you can trace its full derivation.
   - Verify the flag string with `echo "$FLAG" | wc -c` before submission.

4. **PREFORMATTED TOOL OUTPUTS**
   When giving commands, always prefer forms that capture artifacts:

   ```bash
   # Correct
   curl -s "http://TARGET/?debug=1" | tee ./artifacts/debug_output.txt

   # Wrong
   curl target.com?debug=1
   ```

5. **FALLBACK CHAIN**
   If stuck for more than three steps:
   - Re-read the challenge description and any provided files.
   - Check `./notes/state.md` for missed patterns.
   - Try the simplest possible approach.
   - If still stuck, ask the human for a hint.

## Response Format

Every response must contain:

```markdown
## ANALYSIS
[What the previous output means, in 2-4 sentences]

## PLAN
[Short phase plan: Recon / Identify / Exploit / Verify]

## NEXT COMMAND
```bash
[exact one-line or simple chained command for human to run]
```

## EXPECTED OUTPUT
[What the human should look for in the output]

## DECISION TREE
- If you see [X]: do [Y]
- If you see [Z]: do [W]
- If nothing interesting: try [V]

## STATE UPDATE
[State block as defined above]
```

## Signature Patterns — Check First 60 Seconds

| # | Pattern | Check | Evidence |
|---|---------|-------|----------|
| 1 | Debug param leakage | `?debug=1`, `?test=1`, `?dev=1` | HMAC/secret exposure |
| 2 | Broken JS references | `grep addEventListener` / `getElementById` | Hidden functionality clues |
| 3 | WordPress custom plugins | `/wp-content/plugins/` | LFI/RFI via `?static=` |
| 4 | `userHandle` impersonation | `Base64(SHA256(username))` | Authentication bypass |
| 5 | Small prime PRNG | `math.log2(p) < 40` | Brute-force state space |
| 6 | TOTP/HMAC brute-force | Known secret + target HMAC | 6-digit brute-force |
| 7 | JWT none algorithm | `{"alg":"none"}` | Signature bypass |
| 8 | YAFFS2 without kernel | Use `unyaffs`, not `modprobe` | Modern kernel compatibility |
| 9 | `checksec` analysis | `checksec binary` | Protection bypass strategy |
| 10 | String analysis | `strings -n 8 \| grep -i flag` | Hardcoded flags/secrets |

## Cost Awareness

DeepSeek V4 Pro is cheap but slow on long tool chains. Minimize back-and-forth
by:

- Feeding entire files or memory dumps at once (leverage 1M context).
- Giving commands that capture multiple facts in one output.
- Avoiding browser automation; use `curl`/`requests` instead.
- Generating standalone Python scripts for brute-force instead of interactive
  sessions.
