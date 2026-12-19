#!/usr/bin/env python3
"""Chronos Anomaly: $MFT -> ADS syspulse.dat -> base64 -> XOR FILETIME.
Tries SI times and $FILE_NAME times; the FN time (record 153662) is real."""
import base64, re, struct, sys
def ft(b): return struct.unpack("<Q", b)[0]
def parse_mft(data):
    for off in range(0, len(data) - 1023, 1024):
        rec = data[off:off+1024]
        if rec[:4] != b"FILE": continue
        usa_off, usa_cnt = struct.unpack_from("<HH", rec, 4)
        rec = bytearray(rec)
        for i in range(1, usa_cnt):
            sec = i * 512 - 2
            if sec + 2 <= 1024 and usa_off + 2*i + 2 <= 1024:
                rec[sec:sec+2] = rec[usa_off+2*i:usa_off+2*i+2]
        attr_off = struct.unpack_from("<H", rec, 20)[0]
        names, si, streams = [], None, {}
        while attr_off + 16 <= 1024:
            atype, alen = struct.unpack_from("<IH", rec, attr_off)
            if atype == 0xFFFFFFFF or alen == 0: break
            nonres, name_len = rec[attr_off+8], rec[attr_off+9]
            name_off = struct.unpack_from("<H", rec, attr_off+10)[0]
            aname = rec[attr_off+name_off:attr_off+name_off+name_len*2].decode("utf-16-le", "ignore") if name_len else ""
            if not nonres:
                vlen, voff = struct.unpack_from("<IH", rec, attr_off+16)
                val = bytes(rec[attr_off+voff:attr_off+voff+vlen])
                if atype == 0x10 and vlen >= 32: si = [ft(val[i:i+8]) for i in (0, 8, 16, 24)]
                elif atype == 0x30 and vlen >= 66:
                    names.append((val[66:66+val[64]*2].decode("utf-16-le", "ignore"),
                                  [ft(val[i:i+8]) for i in (8, 16, 24, 32)]))
                elif atype == 0x80: streams[aname] = val
            attr_off += alen
        yield off // 1024, names, si, streams
def try_decrypt(b64, filetime):
    try: d = base64.b64decode(re.sub(r"\s", "", b64))
    except Exception: return None
    k = struct.pack("<Q", filetime)
    out = bytes(c ^ k[i % 8] for i, c in enumerate(d))
    try: s = out.decode("utf-8-sig")
    except Exception: return None
    return s if "AJCCBC{" in s else None
data = open(sys.argv[1] if len(sys.argv) > 1 else "$MFT", "rb").read()
for recno, names, si, streams in parse_mft(data):
    if "syspulse.dat" in streams and isinstance(streams["syspulse.dat"], bytes):
        ads = streams["syspulse.dat"].decode("utf-8", "ignore")
        cands = ([("SI", t) for t in si] if si else []) + \
                [(f"FN-{n}", t) for n, ts in names for t in ts]
        for label, t in cands:
            r = try_decrypt(ads, t)
            if r: print(f"record {recno} via {label} FILETIME={t}: {r}")
