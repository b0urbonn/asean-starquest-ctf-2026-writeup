# Silent Resonance

- **Category:** Steganography
- **Result:** Solved

## Walkthrough

An ambient auditorium recording at 48 kHz came with a sensor telemetry log, and the log was a treasure map: near-ultrasonic energy, two carriers, binary FSK.

1. Read `sensor_telemetry.log` first: energy at 18,500-20,500 Hz, bursts +2.000s to +24.080s, switching between two carriers.
2. FFT/spectrogram the 18-21 kHz band to find the two carrier frequencies and symbol timing. Exact carrier values are not in my notes; the band and timing are, straight from the log.
3. Demodulate: in each symbol window, the stronger tone is the bit.
4. Sync on the frame preamble and decode the framed bytes.

## Why it works

Two tones above hearing is binary FSK. The gap between human hearing and the Nyquist limit is a free covert channel, and the log narrows the search to one band.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py auditorium_ambient.wav` (needs numpy; finds carriers in-band, then demodulates)

## Flag

`AJCCBC{ultr4s0n1c_c0v3rt_str34m-7b946b9a3e02bc26d15e3d8e51b28257}`

## Lesson learned

Read the sidecar log before the payload. It usually points at the channel.
