#!/usr/bin/env python3
"""Time-based blind SQLi in a pcap: per position, longest delay = true char.
Reassembles HTTP flows from the pcapng and measures POST->response delay."""
import collections, re, struct, sys
PCAP = sys.argv[1] if len(sys.argv) > 1 else "network_DataBreach.pcap"
data = open(PCAP, "rb").read(); off = 0; endian = "<"; pkts = []
while off + 12 <= len(data):
    btype, blen = struct.unpack(endian + "II", data[off:off+8])
    if btype == 0x0A0D0D0A:
        magic = struct.unpack("<I", data[off+8:off+12])[0]
        endian = "<" if magic == 0x1A2B3C4D else ">"
        btype, blen = struct.unpack(endian + "II", data[off:off+8])
    body = data[off+8:off+blen-4]
    if btype == 6:
        _, hi, lo, caplen, _ = struct.unpack(endian + "IIIII", body[:20])
        pkts.append((((hi << 32) | lo) / 1e6, body[20:20+caplen]))
    off += blen
flows = collections.defaultdict(list)
for ts, pkt in pkts:
    if len(pkt) < 14 or struct.unpack(">H", pkt[12:14])[0] != 0x0800: continue
    ip = pkt[14:]; ihl = (ip[0] & 0xf) * 4
    if ip[9] != 6: continue
    src = ".".join(str(b) for b in ip[12:16]); dst = ".".join(str(b) for b in ip[16:20])
    tcp = ip[ihl:]; sport, dport, seq = struct.unpack(">HHI", tcp[:8])
    payload = tcp[(tcp[12] >> 4) * 4:]
    if not payload: continue
    if dport == 80: flows[(src, sport, dst, dport)].append((ts, "c2s", seq, payload))
    elif sport == 80: flows[(dst, dport, src, sport)].append((ts, "s2c", seq, payload))
results = []
for items in flows.values():
    streams, first = {}, {}
    for d in ("c2s", "s2c"):
        segs = sorted([x for x in items if x[1] == d], key=lambda x: x[2])
        if not segs: continue
        base = segs[0][2]; buf = bytearray(max(s - base + len(p) for _, _, s, p in segs))
        for _, _, s, p in segs: buf[s-base:s-base+len(p)] = p
        streams[d] = bytes(buf); first[d] = min(t for t, dd, _, _ in items if dd == d)
    c = streams.get("c2s", b"").decode("utf-8", "ignore")
    if "POST /csg/join.php" in c:
        m = re.search(r"substr%28%28select\+flag\+from\+flag%29%2C(\d+)%2C1%29%29\+%3D\+(\d+)", c)
        if m: results.append((int(m.group(1)), int(m.group(2)), first.get("s2c", 0) - first["c2s"]))
flag = "".join(chr(max((r for r in results if r[0] == p), key=lambda x: x[2])[1])
               for p in range(1, 40) if any(r[0] == p for r in results))
print("FLAG:", flag)
