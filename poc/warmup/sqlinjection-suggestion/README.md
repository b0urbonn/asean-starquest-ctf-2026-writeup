# SQLInjection_suggestion

- **Category:** Warm-up (Dec 13)
- **Result:** Solved

## Walkthrough

This capture records someone else's SQL injection. My job was reading the attacker's homework and stitching the exfiltrated pieces back together.

1. Open `SQLInjection.pcap` and extract HTTP request URIs.
2. The requests are `UNION SELECT substr(flag,...)` probes, pulling the flag a few characters at a time.
3. Collect the substr pieces in request order.
4. Stitch them together.

## Why it works

Blind/UNION exfiltration leaks data in the requests themselves. The capture is a transcript; ordering the substr probes reconstructs the secret without touching the server.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py SQLInjection.pcap` (needs tshark)

## Flag

`CSG_FLAG{did_you_use_scapy?}`

## Lesson learned

A capture of an attack is a transcript. Read it in order and the secret reassembles.
