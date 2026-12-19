# The_Key_is_in_the_Air

- **Category:** Warm-up (Dec 13)
- **Result:** Solved

## Walkthrough

A TLS 1.3 capture came with an SSLKEYLOGFILE in the handout. That changes everything: no cryptanalysis, just load the keys.

1. List the handout files before touching the capture. The keylog sitting next to the pcap is the intended path.
2. Load the keylog into tshark/Wireshark with the `tls.keylog_file` preference and reopen the capture.
3. The TLS sessions decrypt in place. Follow the decrypted stream.
4. Read the plaintext flag from the stream.

## Why it works

TLS 1.3 session keys in an NSS keylog let Wireshark derive the traffic secrets and decrypt recorded sessions. Whoever holds the keylog holds the plaintext.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py capture.pcap <keylog-file>` (needs tshark)

## Flag

`flag{SSL_Traf1c_D3crypt3d_Succ3ss}`

## Lesson learned

Inventory the handout first. The key often travels with the data.
