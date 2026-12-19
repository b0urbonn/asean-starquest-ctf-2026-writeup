#!/usr/bin/env python3
"""Run bastion_agent with the accepting key from the extracted DFA."""
import subprocess, sys
BIN = sys.argv[1] if len(sys.argv) > 1 else "./bastion_agent"
KEY = "AUTH-7731-9842-8819"  # unique accepting path through the DFA
print(subprocess.run([BIN, KEY], capture_output=True, text=True).stdout)
