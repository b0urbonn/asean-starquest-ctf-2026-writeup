# Ticket Sentinel

- **Category:** Cryptography
- **Result:** Solved

## Walkthrough

Two AES-GCM tickets shared a nonce. That single reuse leaks the GHASH authentication key, and with it I forged a vault ticket.

1. Check the tickets for repeated nonces first. Two shared a nonce under the same key: that is the whole vulnerability.
2. Work the GHASH polynomial equations from the two tags under that nonce. I recovered `H = 0x5599a99531b8bc5a00d2fdfe9bdb523c`.
3. Build my own `vault_export` ticket, encrypt under the reused keystream, compute a valid tag with the recovered H: `ce67d86ae03ccb7e2735d6fecea77a52`.
4. Present the forged ticket. The vault accepts the tag and opens.

## Why it works

GCM nonce reuse repeats the counter keystream and turns two tags into equations in H. Recover H and you can authenticate anything under that nonce.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py` (GHASH/tag computation with the recovered H; fill ticket fields from the challenge)

## Flag

`AJCCBC{gcm_f0rb1dd3n_gh4sh_k3y-c0df528bedafd8af5cb5a6e7cb78231b}`

## Lesson learned

Repeated GCM nonces are the first thing I check now. It is the number-one GCM mistake in real life too.
