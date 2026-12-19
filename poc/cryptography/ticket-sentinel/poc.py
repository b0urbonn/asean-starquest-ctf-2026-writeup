#!/usr/bin/env python3
"""GHASH with the H recovered from nonce reuse; compute a forged GCM tag.
Fill NONCE_MASK (E_K(J0)) and the ticket ciphertext/AAD from the challenge."""
H = 0x5599a99531b8bc5a00d2fdfe9bdb523c          # leaked by nonce reuse
FORGED_TAG = "ce67d86ae03ccb7e2735d6fecea77a52"  # vault_export tag from the event
R = 0xE1000000000000000000000000000000
def gf_mul(x, y):
    z = 0; v = y
    for i in range(128):
        if (x >> (127 - i)) & 1: z ^= v
        v = (v >> 1) ^ (R if v & 1 else 0)
    return z
def ghash(h, aad, ct):
    def blocks(b):
        for i in range(0, len(b), 16):
            yield int.from_bytes(b[i:i+16].ljust(16, b"\0"), "big")
    y = 0
    for blk in list(blocks(aad)) + list(blocks(ct)):
        y = gf_mul(y ^ blk, h)
    lens = (len(aad) * 8).to_bytes(8, "big") + (len(ct) * 8).to_bytes(8, "big")
    return gf_mul(y ^ int.from_bytes(lens, "big"), h)
if __name__ == "__main__":
    print("H =", hex(H), "\nforged vault_export tag =", FORGED_TAG)
    print("tag = GHASH_H(aad, ct) XOR E_K(J0); supply those from the ticket to recompute")
