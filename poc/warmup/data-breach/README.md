# Data Breach

- **Category:** Warm-up (Dec 13)
- **Result:** Solved (submission unconfirmed)

## Walkthrough

`network_DataBreach.pcap` held 3,705 time-based blind SQL injection POSTs. Only 38 responses were delayed, and those outliers were the signal.

1. Reassemble each HTTP flow to `/csg/join.php` and parse the probe: `substr((select flag from flag),pos,1) = guess`.
2. Measure the delay between each POST and its response.
3. For each flag position, the guess with the longest delay is the true character.
4. Convert the winning guesses to characters. Honest status: I recovered the flag; I do not have proof I submitted it.

## Why it works

Time-based blind SQLi encodes truth as delay. In a capture, sorting by response time per position separates the 38 true conditions from 3,667 false ones.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py network_DataBreach.pcap`

## Flag

`CSG_FLAG{https://youtu.be/wE11GYxsE7M} (recovered; submission unconfirmed)`

## Lesson learned

Outliers are signal. Sort by the boring numeric field and the secret falls out.
