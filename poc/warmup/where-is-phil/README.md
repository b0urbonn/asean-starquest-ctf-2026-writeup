# Where is Phil

- **Category:** Warm-up (Dec 13)
- **Result:** Solved

## Walkthrough

Carving `chall_2.img` gave me a deleted `secret.zip` with a zeroed PK header. A zeroed header is a repair job, not a dead end.

1. Carve deleted files from the image. `secret.zip` comes out but unzip refuses it.
2. Inspect the first bytes: the `PK\x03\x04` local-file signature was zeroed.
3. Restore those four bytes.
4. Open the repaired archive with password `password` and read the flag.

## Why it works

ZIP readers trust the local-file signature to start parsing. Zeroing it hides the archive from tools, but the rest of the structure is intact, so restoring 4 bytes revives it.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py secret.zip`

## Flag

`flag{H3ader_1s_D3str0y3d}`

## Lesson learned

A broken header is usually a 4-byte fix. Repair before you give up on a file.
