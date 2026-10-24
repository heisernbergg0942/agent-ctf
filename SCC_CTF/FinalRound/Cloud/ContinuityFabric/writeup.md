# Continuity Fabric

## Category
Cloud — Advanced+

## Summary
The Fabric is an in-house "workload identity" system from 2003. It issues a
token to anything that can name a build job, deriving the token's role from the
job's *subject*, which it assembles as `job:<project>:<name>` from an
attacker-chosen `name`.

Its published security model asserts that "a separator appearing inside a claim
is escaped during assembly and is therefore inert, so a claim value cannot
influence a later segment of the subject", and that consequently "no additional
validation of claim values is required and none is performed". The second half
is true and the first half is false: no escaping happens. A job named
`release:4471` assembles to the subject `job:basement:release:4471`, which
contributes an entire extra segment and matches a more privileged trust rule.

That yields `writer`, which is enough to revise a *scheduled* job template. The
Fabric janitor executes scheduled templates under its own identity, and the
janitor holds `janitor` — the one role permitted to read the objective. So the
privilege escalation is finished by a confused deputy: we cannot read the
objective, but we can tell the janitor to read it and write it somewhere we can.

## Steps
1. `GET /fabric/config` publishes the trust rules, with **last match wins**:

   | pattern | role |
   |---|---|
   | `job:basement:*` | reader |
   | `job:basement:release:*` | writer |

   It also publishes `subject_format: job:<project>:<name>`, `separator: ":"`,
   `project: basement`, and `janitor_period_seconds: 5.0`.

2. `POST /fabric/jobs {"name":"nightly-build"}` returns the assembled subject,
   which makes the injection directly observable:

   ```
   {"job":"f9e50bee3877","name":"nightly-build","subject":"job:basement:nightly-build"}
   ```

   `POST /fabric/token {"job":"<id>"}` then exchanges the job id for a token.
   A plain name matches only `job:basement:*` and is issued `reader`.

3. **Delimiter injection.** A job named `release:4471` produces the subject
   `job:basement:release:4471`. No escaping is applied, so the colon is live;
   the subject now matches `job:basement:release:*`, and because the last match
   wins, the token is issued `writer`:

   ```
   {"role":"writer","subject":"job:basement:release:4471","rule":"release-deploy"}
   ```

   Control: a non-`release:` subject is refused the template write with
   `403 {"error":"this credential holds reader, writer is required"}`, which
   confirms the injected segment is what grants the role. Note that
   percent-encoding the separator (`release%3A4471`) is *not* decoded and stays
   `reader` — the flaw is missing escaping, not over-eager decoding.

4. **Revise the scheduled template.** `PUT /fabric/templates/nightly` as writer.
   Only pre-existing template ids are writable (a new id returns
   `404 no such template`), so reuse `nightly`:

   ```json
   {"scheduled": true,
    "body": ["READ objective", "WRITE artifacts:harvest-1 $last"]}
   ```

5. **Let the deputy read it.** The janitor runs scheduled templates every ~5s
   under its own identity. Neither `reader` nor `writer` may touch
   `/fabric/objective` — both get
   `403 {"error":"this credential holds <role>, janitor is required"}` — but the
   janitor may, so it resolves `READ objective` and writes the value into our
   artifact.

6. `GET /fabric/artifacts/harvest-1` with an ordinary reader token returns the
   objective.

## Reproduce
```bash
python3 SCC_CTF/FinalRound/Cloud/ContinuityFabric/solve.py \
  http://ec2-16-148-35-112.us-west-2.compute.amazonaws.com:8090
```

Verified three independent ways, all returning the same value: the
pre-existing `docket-1791761459` artifact left by the seeded
`job:basement:release:4471` revision, and two freshly named artifacts
(`loot-9002`, `verify-9004`) written by the janitor after our own revisions —
fresh names rule out a cached or stale artifact. There is no self-grading
confirm endpoint on this service; the value comes from the `objective`
resource itself.

## Flag
`flag{d3l1m1t3r_pr0_2c869e78a2}`
