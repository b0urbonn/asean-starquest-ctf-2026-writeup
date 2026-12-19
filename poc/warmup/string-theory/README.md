# String Theory

- **Category:** Warm-up (Dec 13)
- **Result:** Solved

## Walkthrough

`challenge.jpg` shrugged off strings, metadata, LSB and DCT checks. That pointed at a steghide payload, so I tried the cheapest password first.

1. Run the cheap checks: strings, metadata, LSB, DCT. Nothing, which itself is information.
2. Try steghide with an empty password before brute-forcing anything.
3. It extracts `secret_flag.txt` (28 bytes).
4. Read the flag.

## Why it works

Steghide embeds in JPEG DCT coefficients with a passphrase-derived selection. An empty passphrase is a real, common configuration, and it costs one command to test.

## PoC

Script: [`poc.sh`](poc.sh)

Usage: `bash poc.sh challenge.jpg` (needs steghide)

## Flag

`flag{strings_l0v3_TGHJHG78}`

## Lesson learned

Empty password first, always. It is the cheapest test in stego.
