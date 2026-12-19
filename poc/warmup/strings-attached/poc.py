#!/usr/bin/env python3
"""Find and base64-decode the AuthToken in a carved deleted file."""
import base64, re, sys
PATH = sys.argv[1] if len(sys.argv) > 1 else "kernel_dump.bak"
data = open(PATH, "rb").read()
for m in re.finditer(rb"AuthToken[^A-Za-z0-9+/=]*([A-Za-z0-9+/=]{16,})", data):
    print(base64.b64decode(m.group(1)).decode("utf-8", "ignore"))
for m in re.finditer(rb"[A-Za-z0-9+/=]{24,}", data):
    try:
        s = base64.b64decode(m.group()).decode("utf-8", "ignore")
        if "flag{" in s: print(s)
    except Exception: pass
