#!/usr/bin/env python3
"""DNS answer TTLs, in packet order, are ASCII codes."""
import subprocess, sys
PCAP = sys.argv[1] if len(sys.argv) > 1 else "dns.pcap"
r = subprocess.run(["tshark", "-r", PCAP, "-Y", "dns.flags.response == 1",
                    "-T", "fields", "-e", "dns.resp.ttl"],
                   capture_output=True, text=True)
ttls = [int(x) for line in r.stdout.splitlines() for x in line.split(",") if x.strip().isdigit()]
print(ttls)
print("".join(chr(t) for t in ttls if 32 <= t < 127))
