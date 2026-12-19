#!/usr/bin/env python3
"""Broken_Header negative checks: JPEG segments, embedded signatures,
flag strings, LSB bit planes. All came back empty in the event."""
import re, sys
PATH = sys.argv[1] if len(sys.argv) > 1 else "challenge.jpg"
data = open(PATH, "rb").read()
print(len(data), "bytes; SOI", data[:2].hex(), "EOI at", data.rfind(b"\xff\xd9"))
for sig in (b"PK\x03\x04", b"\x89PNG", b"flag{", b"AJCCBC{", b"Exif", b"ICC_PROFILE"):
    print(sig, [m.start() for m in re.finditer(re.escape(sig), data)][:5])
for plane in range(8):  # LSB planes of the raw bytes
    bits = "".join(str((b >> plane) & 1) for b in data[:8000])
    text = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits) - 7, 8))
    if b"flag" in text.lower(): print("plane", plane, text[:100])
print("no hits = consistent with the event result")
