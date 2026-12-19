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
