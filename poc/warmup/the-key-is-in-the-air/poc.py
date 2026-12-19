#!/usr/bin/env python3
"""Decrypt a TLS capture with the provided keylog and print decrypted streams."""
import subprocess, sys
PCAP = sys.argv[1] if len(sys.argv) > 1 else "capture.pcap"
KEYLOG = sys.argv[2] if len(sys.argv) > 2 else "sslkeys.log"
# -o tls.keylog_file makes tshark decrypt TLS 1.3 sessions in place.
out = subprocess.run(["tshark", "-r", PCAP, "-o", f"tls.keylog_file:{KEYLOG}",
                      "-Y", "tls", "-T", "fields", "-e", "tcp.stream"],
                     capture_output=True, text=True)
streams = sorted(set(out.stdout.split()))
print("TLS streams:", streams)
for s in streams:
    r = subprocess.run(["tshark", "-r", PCAP, "-o", f"tls.keylog_file:{KEYLOG}",
                        "-q", "-z", f"follow,tls,ascii,{s}"],
                       capture_output=True, text=True)
    if "flag{" in r.stdout: print(r.stdout)
