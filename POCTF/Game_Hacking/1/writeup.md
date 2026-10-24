# Leap of Faith

## Category

Game Hacking

## Summary

The Godot client places game completion entirely on the client side. Its end
screen calls `FlagService.request_marker()`, which sends the team credential
files and a nonce from `/instance` to `/api/challenges/47/complete`. The
request contains no gameplay state, score, position, or signed proof that the
goal hoop was reached. Replaying that two-request flow mints the team flag.

## Steps

1. Extract the Godot PCK and recover its scripts with GDRE Tools.
2. Read `auth_check.gd`: it requests a nonce with the two credential headers.
3. Read `FlagToken.gd`: it posts those headers plus that nonce to `complete`.
4. Reproduce the two requests directly using the supplied credential files.

## Reproduce

```bash
python3 solve.py
```

## Flag

POCTF{47.1486.500645ead37dcb8dcbc2c5b51a531113.W5UGFPO46KTKRC3ET2E4MSB7UZ}
