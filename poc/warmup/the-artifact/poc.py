#!/usr/bin/env python3
"""Find the one successful HTTP response in a sea of 404s and export it."""
import subprocess, sys
PCAP = sys.argv[1] if len(sys.argv) > 1 else "extraction.pcapng"
r = subprocess.run(["tshark", "-r", PCAP, "-Y", "http.response.code == 200",
                    "-T", "fields", "-e", "http.request.uri", "-e", "frame.number"],
                   capture_output=True, text=True)
print(r.stdout)
subprocess.run(["tshark", "-r", PCAP, "--export-objects", "http,exported"])
print("objects exported to exported/ - check secret_flag.jpg")
