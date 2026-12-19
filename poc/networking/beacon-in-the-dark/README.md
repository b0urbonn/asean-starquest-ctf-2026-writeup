# Beacon in the Dark

- **Category:** Networking
- **Result:** Solved

## Walkthrough

In `sensor_stream.pcapng`, 186 small packets to UDP/9200 stood out in aggregate before I read a single payload. The type-3 chunks held the data, unencrypted.

1. Count protocols/ports before reading packets. UDP/9200 stands out.
2. Filter to UDP/9200 and parse the typed-chunk payloads. Type-3 chunks carry data; the rest is noise.
3. Order the type-3 chunks and concatenate payloads.
4. Read the flag. No encryption at all, just burial in noise.

## Why it works

The signal was never hidden cryptographically, only statistically. Aggregate counts find the channel; chunk typing finds the data.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py sensor_stream.pcapng` (needs tshark)

## Flag

`AJCCBC{un3ncrypt3d_s3ns0r_chunk_str34m-69513bd5ab12f45abee69696c162b6e9}`

## Lesson learned

Count and sort before reading. The aggregate view finds channels payload-reading misses.
