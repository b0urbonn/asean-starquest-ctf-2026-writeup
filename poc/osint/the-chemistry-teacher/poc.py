#!/usr/bin/env python3
"""Chemistry Teacher portal check: part 1 dog name, part 2 shop name.
Answers from the hunt: Oliang, then BOSCH (exact uppercase)."""
import json, urllib.request
TARGET = "http://3.1.224.56:10110"
def verify(payload):
    req = urllib.request.Request(TARGET + "/api/verify",
                                 data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        body = urllib.request.urlopen(req).read().decode()
        print(body); return json.loads(body)
    except Exception as e:
        print(e); return {}
if __name__ == "__main__":
    r1 = verify({"part": 1, "answer": "Oliang"})
    token = r1.get("part1_token") or r1.get("token") or "<token-from-part1>"
    verify({"part": 2, "answer": "BOSCH", "part1_token": token})
    print("25.0642907, 121.5425583  Wuchang St & Lane 39, Sec.3 Minquan E. Rd, Taipei")
