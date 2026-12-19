# Bylnk IoT App

- **Category:** Warm-up (Dec 13)
- **Result:** Solved

## Walkthrough

I got an APK, `blynk-2-27-34.apk`, and I scanned every file inside it for flag-shaped strings. Plain `strings` was never going to be enough here.

1. Unzip/list the APK contents and scan every entry, not just the dex.
2. Search each entry in ASCII, UTF-16LE, UTF-16BE, and base64. Android manifests and resource string pools are UTF-16, so that encoding is where I expected the hit.
3. Check the zip comment too, and base64 blobs that decode to a flag.
4. Read the single hit: UTF-16 text inside `AndroidManifest.xml`. I ran the same scanner on a control APK and got zero false hits, so the hit was real.

## Why it works

Android stores manifest strings as UTF-16. A scanner that only looks for ASCII `flag{` walks straight past it. Matching the encoding to the container is the whole trick.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py blynk-2-27-34.apk`

## Flag

`flag{drp32k77.todoinfonet.com}`

## Lesson learned

Match the encoding to the container before declaring a file clean.
