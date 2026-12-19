# Echoes of Exfiltration

- **Category:** Networking
- **Result:** Solved

## Walkthrough

DNS queries to `telemetry.ns-edge-sync.com` carried 27 base32 chunks in subdomain labels, session `a7f2`. Decoded, still encrypted. The SYN label carried the key token.

1. Hunt anomalous DNS: 27 base32 chunks in subdomain labels, session `a7f2`.
2. Base32-decode each chunk in sequence order. Still encrypted, 532 bytes. I ruled out repeating XOR, decoy keystreams, RC4/PRNG, AES/ChaCha from session values.
3. The click: SYN label token `c4f9a12b`. Each chunk is XORed with the first bytes of `sha256("c4f9a12b:<seq>")`, a per-chunk keystream.
4. Concatenate: gzip, then tar, then `confidential_report.txt`.

## Why it works

Per-chunk keystreams derived from a handshake token defeat single-key analysis. The token had to travel with the data, and it did, in the SYN label.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py chunks.txt` (one base32 label per line, in order)

## Flag

`AJCCBC{dns_subd0m41n_c0v3rt_3xf1l-f346038e59d23622173734bc6312b5f9}`

## Lesson learned

If the receiver can decrypt, the key traveled somehow. Find where.
