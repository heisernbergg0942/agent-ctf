# Not my fault

## Category
Team Work / Forensics + Malware + OSINT

## Summary
The encrypted evidence archive contained user browser artifacts and a downloaded executable. Browser history showed the user visited a GitHub repository immediately before downloading `IDMTrialResetSim.exe`. The executable was a PyInstaller payload designed to collect browser credentials. Decrypting the recovered Firefox profile revealed the targeted credential value. The attacker's GitHub bio contained the clue `ismeyyyyybo`, which normalizes to `is mey bo`; this pivots OSINT from `boromeychan` to the identity/handle `Mey Bo` / `Bo Mey` (for example `bo__mey`). The attacker DOB was confirmed as `12-nov-2004`.

## Steps
1. Decrypted `sreynich_evidence.zip` using the provided password `!ZE3RFFpmg#w8uJ6!3`.
2. Inspected browser history and downloads. The relevant URL was `https://github.com/boromeychan/mey-IDM_Trial`.
3. Traced the release asset `IDMTrialResetSim.zip` / `IDMTrialResetSim.exe` and unpacked the PyInstaller executable.
4. Confirmed the program's real purpose was browser credential collection from Edge, Chrome, and Firefox artifacts.
5. Decrypted recovered Firefox `key4.db` and `logins.json`; recovered password `Sav3_passw0rd_in_l0cal_ort_saf3_te_d3ng_n0v`.
6. Checked GitHub metadata for `boromeychan`; the account creation date was only service metadata, not a DOB.
7. Parsed the GitHub bio clue `ismeyyyyybo`: collapse the repeated filler `y` characters to get `ismeybo`, i.e. `is Mey Bo`.
8. Pivoted OSINT to `Mey Bo` / `Bo Mey` / `bo__mey`, then confirmed the attacker date of birth as `12-nov-2004`.

## Reproduce
```bash
python3 FinalRound/Team_Work/Not\ my\ fault/solve.py
```

## Flag
MPTC{https://github.com/boromeychan/mey-IDM_Trial_Sav3_passw0rd_in_l0cal_ort_saf3_te_d3ng_n0v_12-nov-2004}
