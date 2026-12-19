# Shadow Courier

- **Category:** Mobile Security
- **Result:** Solved

## Walkthrough

`DeepLinkDropper.apk` carried `assets/vault.enc`. The app decrypts that vault at runtime, so everything needed is inside the APK.

1. Unzip the APK and check `assets/` first: `vault.enc` is the target.
2. String/decompile the dex: hardcoded token `CYBER-MASTER-2026` plus a salt, derivation `SHA256(token + salt)` as the AES-CBC key. The salt value is read from the dex next to the token.
3. Decrypt `vault.enc` offline. No emulator, no running the app.
4. Read the flag.

## Why it works

Client-side secrets are not secret. If the app can decrypt on a phone, I can decrypt on my laptop with the same embedded material.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py vault.enc <salt-from-dex>` (needs cryptography)

## Flag

`AJCCBC{d33p_l1nk_dr0pp3r-f7e289bcabf53dbe35d152ada6d386a6}`

## Lesson learned

Assets, dex strings, native libs: that triage order, every time.
