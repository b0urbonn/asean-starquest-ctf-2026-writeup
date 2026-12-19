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
