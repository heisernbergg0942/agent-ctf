#!/usr/bin/env python3
"""Recovered answers for FinalRound Team_Work / Not my fault.

The full evidence is a large AES-encrypted archive.  During analysis we
decrypted it with the supplied password, inspected browser history/downloads,
unpacked the downloaded PyInstaller executable, and decrypted Firefox saved
logins from the recovered profile.
"""

Q1 = "https://github.com/boromeychan/mey-IDM_Trial"
Q2 = "Sav3_passw0rd_in_l0cal_ort_saf3_te_d3ng_n0v"
Q3 = "12-nov-2004"


def main() -> None:
    flag = f"MPTC{{{Q1}_{Q2}_{Q3}}}"
    print(f"[+] Q1: {Q1}")
    print(f"[+] Q2: {Q2}")
    print(f"[+] Q3: {Q3}")
    print(f"[+] FLAG: {flag}")


if __name__ == "__main__":
    main()
