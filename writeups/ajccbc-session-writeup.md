# AJCCBC CTF — Session Writeup (Narrative)

This is the story of how each flag was actually found — the thinking, the dead
ends, and the moment each puzzle clicked. Four challenges solved on
`3.1.224.56` (plus a SmarterMail one documented separately).

---

## 1. Metabase Analytics Server — `http://3.1.224.56:10030`

**How it started:** The brief said the login was "secure" but the public API
"tells a different story." First thing I did was look at what the server
volunteers for free — the login page HTML leaked the exact version:
**Metabase v0.58.12**.

**The flaw:** That version is vulnerable to **CVE-2026-72898** — an
unauthenticated SQL injection in `POST /api/session/reset_password`. The
endpoint's request schema is an open map, so extra JSON keys pass straight
through to the SQL layer, and a `user-id` field shaped as
`{"raw": "<SQL>"}` executes arbitrary stacked SQL via HoneySQL `:raw`.

**What I did:** Instead of resetting a password, I used the injection to
*plant* a session — inserted a row into `core_session` with a session key I
chose (`key_hashed = sha512(my_key)`). Then I just sent
`Cookie: metabase.SESSION=<my_key>` and I was logged in as
`admin@nexus-bi.internal` with `is_superuser: true`. Two practical gotchas:
the endpoint is rate-limited (keyed on the `password` field — a unique password
per request bypasses it) and forged sessions intermittently 401, so retries
were needed.

**Going deeper:** Admin access let me run native queries. The connected H2
database was broken by another player, so I fixed the connection details to
point at the bundled sample DB. With query access I found the app DB lives at
`/metabase.db/` on the host — but reading files needed actual RCE, which came
from a second bug: **CVE-2026-59827** (H2 unsafe deserialization). A public PoC
generates a serialized Java gadget (Clojure `eval` → `Runtime.exec`); sending
it as `SELECT CAST(X'<hex>' AS OTHER)` made the server run shell commands. I
exfiltrated output by having the server write results into a collection
description via its own internal API.

**The loot:** `ls /app` showed `flag.txt`, `datasource_notes.txt`, and the H2
app DB. `cat /app/flag.txt` gave the flag's tail; the head was sitting in a
`CLASSIFIED_VAULT` table inside the app DB. Other players had left decoy cards
and fake flags — I verified against the seeded vault row and the
image-build-time file to be sure.

**Flag:** `AJCCBC{m3t4b4s3_cve_2026_72898_sqli_cve_2026_59827_h2_rce_4tIq6vZKw99rTm6n}`

---

## 2. Iron Monolith — `http://3.1.224.56:10070`

**How it started:** A rock band that vanished, a forgotten file server, and a
rumor that the album cover hides a message. The site turned out to be a
**Monsta FTP 1.8.8** web client — and anonymous login just worked.

**What I found anonymously:** The anonymous FTP home had a
`backup_passwords.txt` with ~49 staff passwords, plus ops notices. One notice
bragged about a "CVE-2026-50501 path disclosure" (fixed elsewhere — dead end),
and another said staff now log in with their studio accounts.

**The pivot:** I took the leaked passwords and stuffed them against the
known usernames (`marcus_reed`, `julian_vane`, `elena_vance`, `studio_ops`).
`elena_vance : V0ltRuptur3!2026` worked. Her folder was the "Studio Master
Archive": liner notes PDF, a security debrief, calibration report, manifests.

**The puzzle:** `SECURITY_DEBRIEF.txt` said the liner notes contain a
"steganographic Caesar cipher" pointing to "evil numbers" — **even parity
bitcount** — "across the track stem indices." I extracted the PDF with
`pymupdf`: a `SYS_CODE` number sequence and **107 stems**, each prefixed with
a 2-digit hex code.

**The decode:** Hex→ASCII produced a 107-char string that *looked* like an
encrypted flag — I spent a while trying Caesar shifts, Vigenere keys, Bacon's
cipher, parity-bit grouping, SYS_CODE as a key... all garbage. The actual
trick was simpler and sneakier: the characters at stem **indices whose binary
form has an even number of 1-bits** spell the flag directly. The ASCII string
was a decoy; the index parity was the real selector.

**Flag:** `AJCCBC{d3stroy_3v1l_c0rp_w1th_p4r1ty_zjG0LrJS5Pd32jI8}`

---

## 3. Naval Struts — `http://3.1.224.56:10090`

**How it started:** "An old naval intelligence portal... a very different era
of web security." `.action` URLs and a `JSESSIONID` cookie gave it away:
**Apache Struts 2**. The JSON status endpoint even leaked a version string.

**Dead ends first:** `/portal/officer/` had an HTML comment with interim
credentials (`duty_officer_temp / InterimAcc3ss!2026`) — login worked but gave
"PENDING APPROVAL" with zero records. The "sealed records" API just returned
the same redacted base64 blob for every clearance level. Both were flavor.

**The vuln:** Struts 2.0–2.3.15 evaluates `redirect:`/`redirectAction:`
parameters as **OGNL** — CVE-2013-2251 / **S2-016**. `?redirect:${3*7}`
returned `Location: /21`. Confirmed injection.

**Weaponizing it:** Static method calls fail until you reset member access
(`(#_memberAccess=@ognl.OgnlContext@DEFAULT_MEMBER_ACCESS)`). `ProcessBuilder`
constructors were blocked but `Runtime.exec` worked — except it tokenizes on
whitespace, so no shell quoting tricks. The clever part: **the OGNL result
becomes the `Location` header of the redirect**, so I exfiltrated data by
making OGNL read files (`FileReader`+`Scanner`) or run commands and return
their stdout as the redirect target.

**The loot:** `uid=1001(tomcat)` confirmed RCE; `/app/flag.txt` contained a
security debrief that literally names the vuln and the official flag.

**Flag:** `AJCCBC{struts2_s2_016_d3cl4ss1f13d_0gnl_rce_v4ult_X6zk4CUjS9c2kt2q}`

---

## 4. NovaCorp Linked Pivot — `http://3.1.224.56:10100`

**How it started:** A "strangely empty" corporate page whose only real content
was hints: config lives at `/opt/webapp/app.conf`, and a "Sync Agent Listener"
sits on `tcp/10101`. Port scan showed `22`, `10100` (Apache), and `10101` —
which turned out to speak **TDS (MSSQL)** when `tsql` got a proper
"Login failed" back.

**Step 1 — web compromise:** The Apache version was vulnerable to
**CVE-2021-41773** path normalization. `/icons/` is an alias, and
`/icons/.%2e/%2e%2e/%2e%2e/%2e%2e/etc/passwd` read arbitrary files as
`www-data`. From there I read `/opt/webapp/app.conf`, which pointed at
`.env.legacy`, `db_failover_notes.txt`, etc.

**Step 2 — creds:** `/opt/webapp/.env` had the live DB credentials:
`novacorp_sync : SyncW4r3h0us3!2026`. Two other credential files were decoys —
the "failover" password was explicitly last quarter's (rotated), the legacy
reporting creds were expired, and the SSH key was labeled fake.

**Step 3 — first pivot:** Logged into MSSQL as `novacorp_sync` (read-only).
`sys.servers` showed a linked server `INTERNAL_DB → host2-mssql` with RPC
enabled, plus a dead `LEGACY_REPORTING` link. `EXEC (...) AT INTERNAL_DB`
landed me on the internal box as `svc_warehouse_sync` — also read-only, with a
suspicious `CmdQueue`/`CmdOutput` pair (a command-bridge pattern) but INSERT
denied.

**Step 4 — the identity trick:** On host2, `sys.server_permissions` showed
`svc_warehouse_sync` holds **`IMPERSONATE` on `sql_maint_agent`** — the
"user identities interact" hint from the brief. `EXECUTE AS LOGIN` switched my
context to the maintenance account, which had an `EXECUTE` grant on
`xp_cmdshell` scoped to `SecureCoreDB` — bypassing the fact that server-level
`xp_cmdshell` was disabled.

`EXEC dbo.xp_cmdshell 'cat /app/flag.txt'` inside that context returned the
flag debrief — which documents the whole chain back at you.

**Flag:** `AJCCBC{n0v4c0rp_p4th_tr4v3rs4l_l1nk3d_mssql_xp_cmdsh3ll_tCGmaZ7LFEezJxsQ}`

---

## Patterns that kept working

- **Version/fingerprint first** — every challenge leaked its stack somewhere
  cheap (login page, JSON endpoint, `.action` URLs, `Server:` header).
- **Decoys are everywhere** — leaked creds, fake flags, revoked passwords,
  redacted endpoints. The real loot was always one layer deeper and
  corroborated by a second source.
- **Exfil via side channels** — Metabase wrote results into card descriptions;
  Struts returned data in the `Location` header; NovaCorp used `EXEC AT` as the
  tunnel. None of the exploits needed a clean shell.
