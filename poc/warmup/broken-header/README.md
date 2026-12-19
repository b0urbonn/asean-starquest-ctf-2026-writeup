# Broken_Header

- **Category:** Warm-up (Dec 13)
- **Result:** Unsolved (Dec 13)

## Walkthrough

Zero solves platform-wide. I checked the meme-cat JPEG exhaustively, and my conclusion then and now: the upload itself was probably broken.

1. Checked segments, EXIF and ICC slack, embedded signatures.
2. XOR and base64 variants, every bit plane, SOF dimension patching.
3. LSB variants, JSteg/F5 extraction, steghide with thousands of context passwords, outguess.
4. Nothing. Proving that carefully is also a result, even if it does not feel like one.

## Why it works

Exhaustive negative results matter: they separate 'I missed it' from 'it was not there'. Platform-wide zero solves supports the broken-upload read.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py challenge.jpg` (negative checks: segments, strings, LSB planes)

## Flag

`No flag. Unsolved.`

## Lesson learned

Sometimes the challenge is just busted. Document the checks and move on.
