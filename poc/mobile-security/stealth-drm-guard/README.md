# Stealth DRM Guard

- **Category:** Mobile Security
- **Result:** Solved

## Walkthrough

A tiny visible dex, an encrypted `assets/stage2.bin`, and `libdrmguard.so`: a loader pattern. I took the static route and decrypted stage 2 myself.

1. Recognize the loader pattern in `StealthDRM.apk`. Skip the loader UI; find the key derivation.
2. Reverse the ChaCha20 key derivation in `libdrmguard.so` and decrypt `stage2.bin` statically. Derived key/nonce come out of the native lib in this step.
3. Stage 2 is a second dex. Read `LicenseManager` in it.
4. Solve its token equations for the license key, decrypt the license ciphertext.

## Why it works

Encrypted second stages only move the secret one layer down. The derivation ships in the native lib, so static reversal reaches the same plaintext as runtime hooking.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py stage2.bin <key-hex> <nonce-hex>` (needs cryptography)

## Flag

`AJCCBC{fr1da_unh00k_gu4rd-dede786c3f19938f9c9454ad1a8dcba8}`

## Lesson learned

Loader pattern means: find the derivation, decrypt the stage, read the real code.
