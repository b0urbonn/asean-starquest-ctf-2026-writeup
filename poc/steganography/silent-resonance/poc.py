#!/usr/bin/env python3
"""Ultrasonic binary FSK: find two carriers in 18.5-20.5 kHz, demodulate.
Symbol timing comes from the telemetry log bursts (+2.000s..+24.080s);
tune SYMBOL_S against the spectrogram if the framing does not sync."""
import sys, wave
import numpy as np
WAV = sys.argv[1] if len(sys.argv) > 1 else "auditorium_ambient.wav"
START_S, END_S, SYMBOL_S = 2.000, 24.080, 0.05
w = wave.open(WAV); rate = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
if w.getnchannels() > 1: x = x[::w.getnchannels()]
seg = x[int(START_S*rate):int(END_S*rate)]
spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
freqs = np.fft.rfftfreq(len(seg), 1/rate)
band = (freqs >= 18500) & (freqs <= 20500)
top = freqs[band][np.argsort(spec[band])[-40:]]
# two carrier clusters: split top peaks at the median gap
top = np.sort(top); split = top[np.argmax(np.diff(top))]
f_lo, f_hi = top[top <= split].mean(), top[top > split].mean()
print(f"carriers ~ {f_lo:.0f} Hz / {f_hi:.0f} Hz")
def tone_power(chunk, f):
    t = np.arange(len(chunk)) / rate
    return abs(np.sum(chunk * np.exp(-2j * np.pi * f * t)))
bits, step = [], int(SYMBOL_S * rate)
for i in range(0, len(seg) - step, step):
    c = seg[i:i+step]
    bits.append(1 if tone_power(c, f_hi) > tone_power(c, f_lo) else 0)
print("bits:", "".join(map(str, bits[:200])), "...")
for off in range(8):  # try byte alignments, print printable decodes
    bs = bytes(int("".join(map(str, bits[off+i:off+i+8])), 2)
               for i in range(0, len(bits) - off - 7, 8))
    if b"AJCCBC{" in bs: print(bs)
