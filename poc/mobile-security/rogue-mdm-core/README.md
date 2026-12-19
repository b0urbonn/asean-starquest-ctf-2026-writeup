# Rogue MDM Core

- **Category:** Mobile Security
- **Result:** Solved

## Walkthrough

The Java layer was a shell; the real check lived in `libmdmcore.so`, shipped for arm64 and x86_64. I reversed the x86_64 build and inverted the transform.

1. Unzip `RogueMDM.apk`. Java is a shell; the check is native.
2. Reverse `lib/x86_64/libmdmcore.so`. Same logic, friendlier instruction set. Two ABIs means I get to choose; I take the easy one.
3. Understand the JNI S-box/checksum transform, invert it against the baked-in comparison values. The S-box table is read out of the .so in this step.
4. Accepted passcode: `MDM-ALPHA-SEC-26`. Verify it to release the flag.

## Why it works

Moving checks to native code slows analysis; it does not stop it. An invertible transform plus known comparison values gives the passcode directly.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py` (prints the recovered passcode and the inversion outline)

## Flag

`AJCCBC{jn1_sbox_ch3ck5um-7e750c1d7798b48ed0d4499c9467acaf}`

## Lesson learned

If they ship an x86_64 build, take the gift.
