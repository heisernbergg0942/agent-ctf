# Impossible Login

## Category
Binary Exploitation

## Summary
The service blocks direct root logins by checking the username immediately after
reading it. The password is then read with unbounded `scanf("%s")` into a stack
buffer located 32 bytes before the username buffer. Overflowing the password
buffer rewrites the username to `root` after the root check but before
`login()` compares credentials.

## Steps
1. `main()` reads username into `[rbp-0x20]`.
2. It blocks users whose first four bytes are `root`.
3. It reads password into `[rbp-0x40]` with unbounded `scanf("%s")`.
4. The password buffer is 32 bytes before the username buffer, so a 32-byte
   password prefix followed by `root` overwrites the username.
5. `login()` compares stored credentials with `strncmp(stored, input,
   strlen(stored))`, so the password only needs to start with root's password.

Payload:

```text
Username: guest
Password: cant_guess_thisXXXXXXXXXXXXXXXXXroot
```

## Reproduce
Local proof:

```bash
python3 MetaCTF/Impossible\ Login/solve.py
```

Remote usage:

```bash
python3 MetaCTF/Impossible\ Login/solve.py --host HOST --port PORT
```

Add `--ssl` if the instance requires TLS/SNI.

## Local Proof
```text
Welcome Back root
Here is your personalize flag: MetaCTF{Local_Root_Login_Proof}
```

## Flag
The local MOTD flag is proof-only. Run the solver against the live service to
recover the real instance flag.
