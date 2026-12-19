#!/usr/bin/env bash
# steghide with an empty password, then read the extracted file.
IMG="${1:-challenge.jpg}"
steghide extract -sf "$IMG" -p "" -f
cat secret_flag.txt
