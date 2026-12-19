#!/usr/bin/env python3
"""Run the Spectre VM with the token recovered from the disassembly."""
import subprocess, sys
RUNNER = sys.argv[1] if len(sys.argv) > 1 else "./spectre_runner"
FIRMWARE = sys.argv[2] if len(sys.argv) > 2 else "firmware.spc"
TOKEN = "SP3CTR3!"  # inverted from the firmware token checks
r = subprocess.run([RUNNER, FIRMWARE], input=TOKEN + "\n",
                   capture_output=True, text=True)
print(r.stdout, r.stderr)
