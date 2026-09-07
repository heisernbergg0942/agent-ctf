# ICMP Industries

## Category
Web

## Summary
The profile URL exposes a numeric profile ID. Changing `/profile/13/` to other
IDs reveals another user's profile without authorization. Profile `6` is the
intended clue profile: `Mr. McFlags` with username
`you_are_now_a_1337_url_h4x0r`. The homepage contact form then exposes the flag
as a placeholder value.

## Steps
1. Open the supplied profile URL and note the numeric ID:
   `/icmpwebsite/profile/13/`.
2. Enumerate nearby IDs.
3. Visit `/icmpwebsite/profile/6/` and identify the clue profile
   `Mr. McFlags`.
4. Inspect `/icmpwebsite/`; the contact form phone field has
   `placeholder="flag:sneaky_submission"`.

## Reproduce
```bash
python3 FirstRound/Web/Chall/ICMPIndustries/solve.py
```

Expected output:
```text
[+] Found profile 6: Mr. McFlags / you_are_now_a_1337_url_h4x0r
[+] FLAG: flag:sneaky_submission
```

## Flag
flag:sneaky_submission
