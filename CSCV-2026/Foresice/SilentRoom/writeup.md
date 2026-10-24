# Silent Room

## Category
Forensics

## Summary
The E01 image contains a small NTFS laptop profile for user `A`. Browser history, Chrome cache, and an encrypted ChatApp database show that the visible Babarian Hotel room 403 receipt was superseded by a later StayHub reservation. The active reservation state points to room 401 at Hana River Side in Da Nang, and a cached proof object is XOR-encrypted with a key derived from the ticket PNR, reservation status, room, hotel, and city.

## Steps
1. Verified `SilentRoom_public.7z` against the supplied SHA256 and extracted `evidence.E01`.
2. Exported the E01 to raw with `ewfexport`, then listed the NTFS partition at sector offset 128.
3. Recovered the user profile files and Chrome cache with `tsk_recover -a -o 128`.
4. Read Chrome history and cache:
   - `booking_BAB_403_receipt.html` showed old room `403` at Babarian Hotel.
   - `f_000021` showed `BAB-403DN` was superseded by `HSR-260820-0401`.
   - `f_000041` showed active reservation `HSR-260820-0401`, state `2`, room `401`.
   - `f_000020` mapped state `2` to `confirmed`.
   - `f_000054` showed the newer visible preview: Hana River Side, Da Nang.
5. Decrypted ChatApp messages using `SHA256("chatapp-web-v2|fi-operator-73|FI-217")` as the AES-256-CBC key. The chat gave the XOR key recipe:
   `PNR|status|room|lodging-without-spaces|city-without-spaces`.
6. Used key `NSE1842|confirmed|401|HanaRiverSide|DaNang` to XOR Chrome cache object `f_000089`, producing the final proof PNG.

## Reproduce
```bash
python3 solve.py
```

## Flag
CSCV2026{F04nd_h3r_4t_401_HanaRiverSide_DaNang_fm0923812}
