#!/usr/bin/env python3
"""Carve the ZIP appended after a JPEG EOI and extract it (password: Armstrong)."""
import io, sys, zipfile
IMG = sys.argv[1] if len(sys.argv) > 1 else "challenge.jpg"
PASSWORD = b"Armstrong"  # from the JPEG comment segment
data = open(IMG, "rb").read()
pk = data.find(b"PK\x03\x04", data.find(b"\xff\xd9"))
assert pk != -1, "no appended ZIP found"
z = zipfile.ZipFile(io.BytesIO(data[pk:]))
print(len(z.namelist()), "entries (mostly decoys)")
# Filter decoys: keep entries whose content contains a flag pattern.
for name in z.namelist():
    try: body = z.read(name, pwd=PASSWORD)
    except Exception: continue
    if b"flag{" in body: print(name, body[:200])
