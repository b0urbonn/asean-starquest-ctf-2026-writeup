# Chronos Anomaly

- **Category:** Forensics
- **Result:** Solved

## Walkthrough

Security.evtx event 4688 showed an EncodedCommand pointing at an alternate data stream, `syspulse.dat`. Base64, XORed with a FILETIME, and the trick was which timestamp.

1. Decode the 4688 EncodedCommand in Security.evtx. It is the map: read ADS `syspulse.dat` off `diagtrack_cache.dat`, base64-decode, XOR each byte with the 8-byte little-endian FILETIME of LastWriteTimeUtc, repeating.
2. Parse the $MFT with update-sequence fixup; pull the ADS content and every timestamp candidate for the record.
3. Standard-information times were timestomped. The $FILE_NAME time from record 153662 is the real one.
4. XOR with that FILETIME, strip the BOM, read the JSON payload and the flag.

## Why it works

Timestomping edits the attribute everyone reads. $FILE_NAME keeps its own times, and when two records disagree, the disagreement is the clue.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py <$MFT-path>`

## Flag

`AJCCBC{mft_t1m3st0mp_4ds_hunt-faed7d39aa0e6c7222ce39fa48ef7f2f}`

## Lesson learned

When two records disagree, that disagreement is usually the whole clue.
