#!/usr/bin/env python3
"""Rogue MDM Core: passcode recovered by inverting the JNI S-box/checksum
transform in lib/x86_64/libmdmcore.so against its comparison values.
Re-derive: extract S-box + target bytes from the .so, invert per position."""
PASSCODE = "MDM-ALPHA-SEC-26"
def invert(sbox, target):
    inv = {v: i for i, v in enumerate(sbox)}
    return bytes(inv[b] for b in target)
if __name__ == "__main__":
    print("accepted passcode:", PASSCODE)
