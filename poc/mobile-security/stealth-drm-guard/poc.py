#!/usr/bin/env python3
"""ChaCha20-decrypt stage2.bin with key/nonce derived from libdrmguard.so."""
import sys
PATH = sys.argv[1] if len(sys.argv) > 1 else "stage2.bin"
KEY = bytes.fromhex(sys.argv[2]) if len(sys.argv) > 2 else b"<32-byte-key-from-lib>"
NONCE = bytes.fromhex(sys.argv[3]) if len(sys.argv) > 3 else b"<16-byte-nonce>"
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms
data = open(PATH, "rb").read()
dec = Cipher(algorithms.ChaCha20(KEY, NONCE), mode=None).decryptor()
out = dec.update(data) + dec.finalize()
open("stage2.dex", "wb").write(out)
print(out[:8], "wrote stage2.dex - read LicenseManager next")
