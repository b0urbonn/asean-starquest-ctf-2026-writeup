# The_Artifact

- **Category:** Warm-up (Dec 13)
- **Result:** Solved

## Walkthrough

`extraction.pcapng` was full of 404 junk. I filtered by status code before reading a single payload.

1. Open the capture and count HTTP status codes first.
2. Filter to successful responses. Exactly one hit survives: `GET /secret_flag.jpg`.
3. Export that HTTP object.
4. Read the flag from the exported file.

## Why it works

Noise hides signal only if you read everything. One filter on `http.response.code == 200` collapses thousands of decoys into a single object.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py extraction.pcapng` (needs tshark)

## Flag

`flag{n3tw0rk_f0r3ns1cs_v3ry_n0isy}`

## Lesson learned

Filter by the boring fields first. The outlier is usually the answer.
