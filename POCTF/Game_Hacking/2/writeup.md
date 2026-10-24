# Health Is a Social Construct

## Category

Game Hacking

## Summary

The challenge completion endpoint accepts the two team credential headers and
a newly issued nonce. The final successful request has an empty JSON body, so
it carries no boss health, damage, score, or signed game-state evidence. A
fresh client-style nonce request followed by completion therefore mints the
team marker without playing the shooter.

## Steps

1. Read `game.token` and `team.key` from the downloaded credentials bundle.
2. Request a fresh nonce from `GET /api/challenges/48/instance` with the two
   game credential headers.
3. Send that nonce in `X-POCTF-CHALLENGE-NONCE` to
   `POST /api/challenges/48/complete` with `{}` as the body.
4. Capture the returned `marker` field.

## Reproduce

```bash
python3 solve.py
```

## Flag

POCTF{48.1486.3d8fc4d67d41e50193f05c04426babbb.EW6K2LZAIOU2HCFVCXESDRLNFI}
