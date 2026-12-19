#!/usr/bin/env python3
"""Extract substr(flag,...) probes from a capture and reassemble the pieces."""
import re, subprocess, sys, urllib.parse
PCAP = sys.argv[1] if len(sys.argv) > 1 else "SQLInjection.pcap"
r = subprocess.run(["tshark", "-r", PCAP, "-Y", "http.request",
                    "-T", "fields", "-e", "http.request.uri"],
                   capture_output=True, text=True)
for uri in r.stdout.splitlines():
    q = urllib.parse.unquote_plus(uri)
    if "substr" in q.lower(): print(q)
# Collect the returned pieces in order from the responses to rebuild the flag.
