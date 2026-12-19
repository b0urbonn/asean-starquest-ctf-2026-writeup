#!/usr/bin/env python3
"""Scan every file inside an APK for flag-shaped strings (ASCII/UTF-16/base64)."""
import base64, re, sys, zipfile
APK = sys.argv[1] if len(sys.argv) > 1 else "blynk-2-27-34.apk"
PAT = re.compile(r"[A-Za-z0-9_]{2,20}\{[^}]{3,120}\}")
def scan(name, data):
    hits = set()
    for enc in ("utf-8", "utf-16-le", "utf-16-be"):
        hits.update(PAT.findall(data.decode(enc, "ignore")))
    for blob in re.findall(rb"[A-Za-z0-9+/=]{24,}", data):
        try: hits.update(PAT.findall(base64.b64decode(blob).decode("utf-8", "ignore")))
        except Exception: pass
    for h in sorted(hits): print(f"{name}: {h}")
with zipfile.ZipFile(APK) as z:
    if z.comment: scan("<zip-comment>", z.comment)
    for info in z.infolist():
        try: scan(info.filename, z.read(info))
        except Exception: pass
