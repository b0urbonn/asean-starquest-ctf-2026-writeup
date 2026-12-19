#!/usr/bin/env python3
"""Grep registry hives for the document thread and flag-shaped tokens.
For full ShellBag parsing, run the hives through a registry parser and
read the BagMRU paths; this script finds the thread to pull."""
import re, sys
for path in sys.argv[1:] or ["NTUSER.DAT", "UsrClass.dat"]:
    data = open(path, "rb").read()
    for enc in ("utf-8", "utf-16-le"):
        text = data.decode(enc, "ignore")
        for m in re.finditer(r"[^\x00]{0,80}Q3_Executive_Compensation_Plan[^\x00]{0,80}", text):
            print(path, enc, m.group())
        for m in re.finditer(r"AJCCBC\{[^}]+\}", text): print(path, m.group())
