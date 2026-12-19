#!/usr/bin/env python3
"""Recover LCG parameters from consecutive states, roll forward, decrypt."""
STATES = []       # five consecutive keystream states (known-plaintext XORs)
CIPHERTEXT = b""  # emergency packet bytes
MASK = 2**64 - 1
def recover(s):
    d = [(s[i+1] - s[i]) & MASK for i in range(len(s) - 1)]
    # a = d[2]/d[1] mod 2^64 (use inverse when d[1] is odd)
    a = (d[2] * pow(d[1], -1, 2**64)) & MASK
    c = (s[1] - s[0] * a) & MASK
    return a, c
A_KNOWN, C_KNOWN = 0x5851f42d4c957f2d, 0x14057b7ef767814f  # recovered in the event
if STATES:
    a, c = recover(STATES); print(hex(a), hex(c))
    state = STATES[-1]
    ks = b""
    while len(ks) < len(CIPHERTEXT):
        state = (state * a + c) & MASK; ks += state.to_bytes(8, "little")
    print(bytes(x ^ k for x, k in zip(CIPHERTEXT, ks)))
else:
    print("recovered parameters: a=%#x c=%#x" % (A_KNOWN, C_KNOWN))
    print("fill STATES/CIPHERTEXT from the challenge files to decrypt")
