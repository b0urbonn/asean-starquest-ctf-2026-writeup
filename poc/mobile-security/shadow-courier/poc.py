#!/usr/bin/env python3
"""AES-CBC decrypt vault.enc; key = SHA256(token + salt) from the dex."""
import hashlib, sys
TOKEN = "CYBER-MASTER-2026"  # hardcoded in the dex
PATH = sys.argv[1] if len(sys.argv) > 1 else "vault.enc"
SALT = sys.argv[2] if len(sys.argv) > 2 else "<salt-from-dex>"
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
data = open(PATH, "rb").read()
key = hashlib.sha256((TOKEN + SALT).encode()).digest()
iv, ct = data[:16], data[16:]  # IV-prefixed layout; adjust if dex says otherwise
dec = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
print((dec.update(ct) + dec.finalize()).decode("utf-8", "ignore"))
