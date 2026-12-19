# Russian Doll

- **Category:** Warm-up (Dec 13)
- **Result:** Solved

## Walkthrough

A JPEG with something glued after its end. I checked for appended data first, and the JPEG comment handed me the password.

1. Check for data after the JPEG end-of-image marker (`FF D9`). A full ZIP was appended there.
2. Read the JPEG comment segment before carving anything. It contained the ZIP password: `Armstrong`.
3. Carve the ZIP from its `PK` signature and extract with that password.
4. Do not open files by hand: 77,779 decoys, exactly 1 real file. I filtered by size and content until the real one was left.

## Why it works

JPEG decoders stop at EOI; ZIP readers parse backwards from the End of Central Directory and ignore prepended bytes. Two parsers, two opinions about where the file ends.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py challenge.jpg`

## Flag

`flag{You_Cracked_The_Pin_Armstrong}`

## Lesson learned

Check comments and appended data before anything fancy, and filter decoys by metadata, not by opening them.
