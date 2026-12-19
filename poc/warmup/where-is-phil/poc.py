#!/usr/bin/env python3
"""Repair a zeroed ZIP header and extract with password 'password'."""
import sys, zipfile
PATH = sys.argv[1] if len(sys.argv) > 1 else "secret.zip"
data = bytearray(open(PATH, "rb").read())
data[0:4] = b"PK\x03\x04"          # restore local-file signature
open("secret_fixed.zip", "wb").write(data)
z = zipfile.ZipFile("secret_fixed.zip")
for name in z.namelist():
    print(name, z.read(name, pwd=b"password")[:200])
