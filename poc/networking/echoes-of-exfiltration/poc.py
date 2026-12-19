#!/usr/bin/env python3
"""DNS exfil: base32 chunks XOR sha256(token:seq), then gunzip/untar."""
import base64, hashlib, io, sys, tarfile
TOKEN = "c4f9a12b"  # from the SYN label
PATH = sys.argv[1] if len(sys.argv) > 1 else "chunks.txt"
chunks = [l.strip() for l in open(PATH) if l.strip()]
out = b""
for seq, label in enumerate(chunks):
    raw = base64.b32decode(label.upper() + "=" * (-len(label) % 8))
    ks = hashlib.sha256(f"{TOKEN}:{seq}".encode()).digest()
    out += bytes(c ^ ks[i] for i, c in enumerate(raw))
try:
    tf = tarfile.open(fileobj=io.BytesIO(out), mode="r:gz")
    for m in tf.getmembers(): print(m.name, tf.extractfile(m).read()[:500])
except Exception:
    print(out[:500])
