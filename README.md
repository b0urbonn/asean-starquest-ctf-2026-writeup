# ASEAN StarQuest CTF 2026 — My Writeup

By Raphael Dale R. Ogbac (b0urbonn)

My writeup for the ASEAN StarQuest CTF 2026, held Saturday, 19 December 2026
(9:00–16:00 Bangkok time / 10:00 AM–5:00 PM Philippine time), organized under
the ASEAN-Japan Cybersecurity Capacity Building Centre (AJCCBC). Individual,
online, Jeopardy-style. I finished with 5,200 points, around 20th, 9 of 10 in
Web Exploitation, no hints used.

This repo has the text version: compiled writeups with proof-of-concept steps
for each challenge, the individual challenge writeups, and my playbooks.
The full book (62-page PDF and editable Word version, with screenshots and
charts) is kept separately.

## Contents

- `COMPILED_WRITEUPS.md` — all writeups and playbooks compiled in one file
- `writeups/` — individual challenge writeups (session, Mail Server, Metabase,
  Iron Monolith, Naval Struts, NovaCorp, None Shall Pass)
- `playbooks/` — StarQuest CTF writeup playbook and AJCCBC tutorial playbook
- `ARCHIVE_INDEX.md` — index of the full local archive

## Highlights

- The Chemistry Teacher (OSINT): dog "Oliang", then geolocating a Taipei
  corner photo to Wuchang St & Lane 39, Section 3, Minquan E Rd
  (25.0642907, 121.5425583) and reading the shop as BOSCH.
- None Shall Pass: Apache mod_proxy SSRF (CVE-2021-40438) into an internal
  service, then a JWT alg:none forge.
- Metabase, Iron Monolith, Naval Struts, NovaCorp, Mail Server: full PoC
  chains in the writeups.
- Danny's Secret: unsolved. The attempted PoC and why it failed are in the
  compiled writeup. No flag invented.

## Experience and lessons

The event is a capacity-building opportunity, not just a competition to win
prizes. What I took from it: work only on authorized targets, follow the
rules whether or not anyone is monitoring, be accountable for my own
submissions (AI tools were permitted, but the calls and checking were mine),
and keep notes good enough that a PoC can be reproduced after the timer ends.
