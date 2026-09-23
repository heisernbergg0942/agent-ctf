# Paper Ghost — Sherlock 04: The False Employee (Q9)

## Category
Forensics (Windows triage / Windows Search index)

## Summary
KAPE triage of Clara Voss's laptop (CO-LT-0469) indexes local documents into
Windows Search (`Windows.edb`). The external contractor profile
`EXT-0419.pdf` (Tom Ainsworth, DIOGENES Ticketing Support) was opened and
therefore summarized into `SystemIndex_PropertyStore.System_Search_AutoSummary`.
That field contains the internal ticketing `Username:` / `Password:` pair.

## Steps
1. Open `ProgramData/Microsoft/search/data/applications/windows/Windows.edb`
   with `dissect.esedb` (pyesedb raw reads return the wrong encoding for this
   column; dissect hands AutoSummary back as a decoded string).
2. Enumerate `SystemIndex_PropertyStore`, columns `System_ItemUrl` and
   `System_Search_AutoSummary`.
3. Select the row whose URL contains `DIOGENES_26` and whose AutoSummary
   contains `Password:` — only `EXT-0419.pdf` matches (exactly one hit).
4. Parse tokens after `Username:` and `Password:`.

AutoSummary excerpt (EXT-0419.pdf):
```
Name:               Tom Ainsworth
Internal server:    srv-diogenes-tickets-01.internal
Username:           tainsworth
Password:           D10g3n3s_T1ck3ts#2026
```

## Reproduce
```bash
pip install dissect.esedb
python3 Homes_HTB/Paper_Ghost/solve.py Homes_HTB/Paper_Ghost/extracted/PaperGhost/Triage/C
```

## Flag
tainsworth:D10g3n3s_T1ck3ts#2026
