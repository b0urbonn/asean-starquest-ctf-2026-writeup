# SCADA Pulse

- **Category:** Cryptography
- **Result:** Solved

## Walkthrough

Telemetry packets were XORed with a keystream from a linear congruential generator. Five known-plaintext packets were all I needed to recover the generator itself.

1. XOR each known-plaintext packet with its ciphertext. Plaintext cancels, leaving five consecutive LCG states as the raw keystream.
2. Solve the recurrence `state = state*a + c (mod 2^64)`: differences between states eliminate `c`, ratios of differences give `a`. I recovered `a = 0x5851f42d4c957f2d`, `c = 0x14057b7ef767814f`.
3. Verify each state rolls into the next.
4. Roll the generator forward to the emergency packet, XOR, read it.

## Why it works

An LCG is fully determined by a few outputs. Known plaintext turns ciphertext into raw states, and the recurrence solves with basic modular arithmetic.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py` (edit STATES/CIPHERTEXT at the top with challenge values)

## Flag

`AJCCBC{lc_prng_st4t3_r3c0v3ry-7d006fe85184fdb00350647e604acd3a}`

## Lesson learned

Predictable generators are not encryption. Check what produces the keystream.
