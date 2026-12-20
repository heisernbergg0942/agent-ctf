# Sticky Fingers

## Category
Forensics / Windows registry triage (RecentDocs, USBSTOR, ShellBags)

## Summary
`NTUSER.DAT` records `Q3_Executive_Compensation_Plan.docx` in RecentDocs. The SYSTEM hive identifies a connected SanDisk Ultra Fit USB device, while ShellBag data in `UsrClass.dat` records the USB path `E:\Confidential_Payroll\Executive_Comp\` and a hex-encoded `TOKEN-` value. Decoding that value recovers the flag.

## Steps
1. Extract `sticky-fingers.zip` without changing the original evidence.
2. Search UTF-16LE strings in `NTUSER.DAT`; recover `Q3_Executive_Compensation_Plan.docx` as the accessed proprietary artifact.
3. Identify `SanDisk Ultra Fit USB Device` and its `USBSTOR` record in the SYSTEM hive.
4. Extract the `TOKEN-757362...` ShellBag value from `UsrClass.dat`, located with the `Confidential_Payroll` and `Executive_Comp` path components.
5. Hex-decode the suffix and wrap the decoded token in the required `AJCCBC{...}` format.

## Reproduce
```bash
cd Armstrongctf/forensics/1
python3 -m py_compile solve.py
python3 solve.py sticky-fingers.zip
```

## Flag
AJCCBC{usb_sn1ff_sh3llb4g-8e74997a1e763169d9d30fdf08f2f778}
