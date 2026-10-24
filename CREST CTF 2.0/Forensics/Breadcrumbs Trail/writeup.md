# Breadcrumbs Trail

## Category
Forensics (Linux DFIR — log correlation / privilege-boundary analysis)

## Summary
Overnight, `deploy` used its `sudo` rights to run `/usr/local/bin/rotate-worker --recover`.
The utility then launched a "compatibility runner" from `/var/tmp/.stage/.ws`, which
opened a loopback SSH session as the local `worker` account and restored a worker
history archive (`archive_id=9c7d4e21`, `checkpoint=7f31c2a9`). The matching recovery
manifest records that archive and stores the final flag as a base64 `fragment`.
Every other `CREST{...}` string in the evidence is decoy metadata/annotation.

## Steps
1. **Triage** — all artifacts are ASCII text. `grep -aE 'CREST\{'` finds ~50 decoy
   strings scattered across history, notes, state files and logs.
2. **Map the incident timeline** (01:45–02:18 UTC, 2026-09-18):
   - `srv/app/deploy_notes.txt`: change window opened `01:45`; "deploy requested
     rotate-worker recovery after worker configuration drift"; "compatibility runner
     inherits rotate-worker execution context"; "worker session appeared from loopback";
     `Recovery archive 9c7d4e21 ... checkpoint 7f31c2a9`.
   - `var/log/auth.log`:
     `01:48:11` failed password for `deploy` from `10.22.8.44`; `01:49:03` accepted
     publickey for `deploy`; `01:50:16` `sudo[1211]: deploy ... USER=root
     COMMAND=/usr/local/bin/rotate-worker --recover`; `01:52:40` accepted publickey
     for `worker` from `127.0.0.1`; `02:14:06` session opened for user `worker`;
     `02:16:01` app-worker "recovered state committed".
   - `var/log/audit/execve.log`: `uid=1002` sudo → `a0=/usr/local/bin/rotate-worker
     --recover` `uid=0 auid=1002`; then `a0=/var/tmp/.stage/.ws --quiet --state
     uid=0 auid=1002`; then `acct="worker" uid=1003 auid=1002` via sshd; then
     `restore_worker.py --archive=9c7d4e21 uid=1003` and `cat /var/tmp/.stage/.state`.
   - `var/log/syslog.log`: `01:50:16 rotate-worker: recovery requested by deploy uid=0`;
     `01:51:04 launching compatibility runner path=/var/tmp/.stage/.ws`;
     `01:52:40 worker context switched to local recovery account`;
     `02:14:06 checkpoint=7f31c2a9 archive_id=9c7d4e21 restore=started`;
     `02:16:01 restore=committed`.
3. **Identify the privilege boundary and account transition**:
   - `deploy` (uid 1002) crosses the sudo boundary to **root (uid 0)**.
   - root's `rotate-worker` spawns an unvetted runner, which pivots again to the
     local **`worker` account (uid 1003)** over loopback SSH — "worker context
     switched to local recovery account". That root→service-account transition is
     the privilege boundary abuse.
4. **Match the recovery manifest** — `var/lib/app/worker/recovery_manifest.conf`
   has `id=9c7d4e21`, `checkpoint=7f31c2a9`, `source=worker-history` (identical to
   the committed `var_lib_app_worker_history_20260918021406.state` and the transient
   `var_tmp_stage_state.txt`), and:
   ```
   encoding=base64
   fragment=Q1JFU1R7QnJlYWRjcnVtYnMyMDI2VHJhaWw5WH0=
   ```
5. **Decode** `Q1JFU1R7QnJlYWRjcnVtYnMyMDI2VHJhaWw5WH0=` → `CREST{Breadcrumbs2026Trail9X}`.
   Unlike the decoy annotations, this fragment is only in the manifest whose id +
   checkpoint match the restore event in every independent log source.

## Reproduce
```bash
cd "CREST CTF 2.0/Forensics/Breadcrumbs Trail"
python3 solve.py
```

## Flag
CREST{Breadcrumbs2026Trail9X}
