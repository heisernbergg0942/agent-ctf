# The Shape of a Query

## Category

Web / GraphQL authorization

## Summary

The direct `user(id)` resolver says it only exposes the current user, and the
`privateNotes` field claims to be owner-only. However, the nested relation
`me.team.members` exposes every team member, including the generated admin
account, and permits selecting `privateNotes` for each result. This bypasses
the direct lookup's authorization check.

## Steps

1. Exchange a fresh `SHAPE1` token at `/session/exchange`.
2. Send the nested query:

```graphql
{ me { team { members { id username role privateNotes } } } }
```

3. Read the admin member's private note containing the flag.

## Reproduce

```bash
python3 solve.py '<fresh SHAPE1 token>'
```

## Flag

POCTF{81.1486.MCFOET72GKNMI544.T6JQWMHPURIPDGNNUUB4FGLHKB}
