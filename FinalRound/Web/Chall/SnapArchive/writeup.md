# SnapArchive

## Category
Web

## Summary
SnapArchive validates uploaded filenames but trusts the `files` array submitted to the backup API. The backend passes those strings directly to GNU tar, so tar options can be injected through JSON and used to execute a command with `--checkpoint-action`.

## Steps
1. The homepage exposed `/api/files`, `/api/backup`, and `/api/info`.
2. `/api/info` disclosed `/tmp/data/uploads` and `/tmp/data/backups`.
3. Source leaked by creating a backup for an absolute path such as `/app/src`, because the API only type-checks `files` entries.
4. `http-core.ts` showed the vulnerable call:
   `tar -czf ${archivePath} -C ${UPLOAD_DIR} ${files}`.
5. A backup request with `--checkpoint=1` and `--checkpoint-action=exec=...` executed a shell command and wrote `env` output into `/tmp/data/uploads/flag_out.txt`.
6. Reading `/api/files/flag_out.txt` revealed the dynamic flag in `DYN_FLAG`.

## Reproduce
```bash
python3 FinalRound/Web/Chall/SnapArchive/solve.py \
  http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com
```

## Flag
FlagY{043e38b80975f0cb65f7f57d676b8377}
