#!/usr/bin/env python3
"""PNG/ZIP polyglot: unzip the badge image, read exfil_report.txt."""
import sys, zipfile
IMG = sys.argv[1] if len(sys.argv) > 1 else "badge_verification.png"
z = zipfile.ZipFile(IMG)  # ZIP reader ignores the PNG prefix
print(z.namelist())
for name in z.namelist():
    body = z.read(name)
    if b"AJCCBC{" in body or name.endswith(".txt"): print(name, body[:500])
