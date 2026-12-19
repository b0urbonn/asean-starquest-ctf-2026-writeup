# N3: Silent signals

- **Category:** Warm-up (Dec 13)
- **Result:** Solved

## Walkthrough

`N3.zip` held `dns.pcap`. I looked at the numeric DNS fields, not just the names, and the TTLs were talking.

1. Unzip and open `dns.pcap`.
2. Read the TTL of each of the 35 DNS answers in packet order.
3. Each TTL holds one ASCII character.
4. Convert the values to characters.

## Why it works

TTL is a numeric field nobody watches, which makes it a clean covert channel: one byte per answer, in order, no payload needed.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py dns.pcap` (needs tshark)

## Flag

`CSG_FLAG{Y0u_N33d_T0_Parse_DNS_TTL}`

## Lesson learned

Numeric header fields are channels. Check TTLs, IDs, and lengths, not just payloads.
