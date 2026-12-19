#!/usr/bin/env python3
"""UDP/9200 typed chunks: keep type-3, order, concatenate.
Chunk layout assumption from the solve: type byte, then payload;
adjust header parsing to the capture if your export differs."""
import subprocess, sys
PCAP = sys.argv[1] if len(sys.argv) > 1 else "sensor_stream.pcapng"
r = subprocess.run(["tshark", "-r", PCAP, "-Y", "udp.port == 9200",
                    "-T", "fields", "-e", "udp.payload"],
                   capture_output=True, text=True)
chunks = []
for line in r.stdout.splitlines():
    raw = bytes.fromhex(line.replace(":", ""))
    if raw and raw[0] == 3: chunks.append(raw[1:])
out = b"".join(chunks)
print(out.decode("utf-8", "ignore"))
