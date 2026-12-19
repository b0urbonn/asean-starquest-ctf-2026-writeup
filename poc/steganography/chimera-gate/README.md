# Chimera Gate

- **Category:** Steganography
- **Result:** Solved (submission unconfirmed)

## Walkthrough

`badge_verification.png` opened like a legit badge. A full ZIP was concatenated after the PNG IEND chunk, and extracting the trailer gave the flag.

1. Compare file size against where the PNG logically ends. Data after IEND is the tell.
2. Unzip the image directly: ZIP readers parse backwards and ignore prepended bytes.
3. Read `exfil_report.txt` from the archive; the flag is in its carved-secret section.
4. Honest status: I recovered the flag from the file; I cannot prove I submitted it.

## Why it works

PNG decoders stop at IEND, ZIP readers start from the end. Parsers disagreeing about where a file ends is the vulnerability, in CTFs and in real DLP bypasses.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py badge_verification.png`

## Flag

`AJCCBC{p0lygl0t_tr41l3r-331c8cea864a8b3fd46202c4b4137a15} (recovered; submission unconfirmed)`

## Lesson learned

Check what hides after the file supposedly ends, and finish the boring last step: submit.
