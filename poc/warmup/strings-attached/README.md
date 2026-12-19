# Strings Attached

- **Category:** Warm-up (Dec 13)
- **Result:** Solved

## Walkthrough

A disk image, `chall_1_needle.img`, with deleted files in it. Deleted is not gone, so I carved first and asked questions after.

1. Carve deleted files from the disk image.
2. Grep the carved files for tokens and base64 blobs. A deleted `kernel_dump.bak` held a base64 AuthToken.
3. Base64-decode the token.
4. Read the flag.

## Why it works

Deletion unlinks directory entries; the bytes stay until overwritten. Carving recovers them, and a base64 token is one decode away from plaintext.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py kernel_dump.bak`

## Flag

`flag{Jimmy_Is_Really_Bad_At_OpSec}`

## Lesson learned

Carve deleted files early. People delete the file and forget the bytes.
