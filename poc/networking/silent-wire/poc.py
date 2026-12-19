#!/usr/bin/env python3
"""Decrypt with keylog, pull the gRPC flow, reassemble zlib chunks."""
import subprocess, sys, zlib
PCAP = sys.argv[1] if len(sys.argv) > 1 else "traffic.pcapng"
KEYLOG = sys.argv[2] if len(sys.argv) > 2 else "sslkeys.log"
r = subprocess.run(["tshark", "-r", PCAP, "-o", f"tls.keylog_file:{KEYLOG}",
                    "-Y", "http2", "-T", "fields", "-e", "http2.data.data"],
                   capture_output=True, text=True)
blob = b""
for line in r.stdout.splitlines():
    try: blob += bytes.fromhex(line.replace(":", ""))
    except ValueError: pass
i = blob.find(b"\x78\xda")  # zlib magic
if i >= 0: print(zlib.decompress(blob[i:]).decode("utf-8", "ignore"))
else: print("no zlib stream found; inspect the gRPC chunks (seq 0-3, CRC32) manually")
