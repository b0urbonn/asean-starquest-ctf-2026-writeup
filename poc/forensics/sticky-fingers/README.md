# Sticky Fingers

- **Category:** Forensics
- **Result:** Solved

## Walkthrough

Registry hives plus `setupapi.dev.log`: USB history territory. A reference to `Q3_Executive_Compensation_Plan.docx` was the thread, and ShellBags held the token.

1. Inventory the package: SYSTEM, SOFTWARE, NTUSER.DAT, UsrClass.dat, setupapi.dev.log.
2. Search the hives for the document reference and related paths.
3. Parse ShellBag entries. ShellBags record folders opened in Explorer and persist after those folders are deleted.
4. Extract the full remembered path. The token embedded in it is the flag.

## Why it works

Deleting a file does not delete the diary entry that recorded opening its folder. ShellBags are that diary.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py NTUSER.DAT UsrClass.dat`

## Flag

`AJCCBC{usb_sn1ff_sh3llb4g-8e74997a1e763169d9d30fdf08f2f778}`

## Lesson learned

Deleting a file does not delete the diary. Check the diary.
