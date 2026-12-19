# Silent Wire

- **Category:** Networking
- **Result:** Solved

## Walkthrough

TLS 1.3 everywhere, plus `sslkeys.log` in the handout. I loaded the keylog, triaged by SNI, and the gRPC flow to the telemetry host was the covert channel.

1. Load `sslkeys.log`; decryption is a settings change.
2. Triage decrypted flows by SNI. `telemetry.crowdsentinel-cloud.com` speaking HTTP/2 gRPC is not browsing.
3. Dissect the gRPC stream: protobuf chunks, sequence 0-3, CRC32 checks confirming order.
4. Concatenate payloads and zlib-decompress. The `78 da` magic gives the format away.

## Why it works

Keylog plus SNI triage turns encrypted noise into a short list of flows. Protobuf chunking with CRCs is just framing; reassemble and decompress.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py traffic.pcapng sslkeys.log` (needs tshark)

## Flag

`AJCCBC{grpc_pr0t0buf_http2_d1ss3ct-6d88331d45745e55d439f183cf09bcf7}`

## Lesson learned

Triage by SNI after decrypting. The weird flow names itself.
