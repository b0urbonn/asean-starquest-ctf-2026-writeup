# Green vs Red

- **Category:** Warm-up (Dec 13)
- **Result:** Solved

## Walkthrough

An Ishihara-style PNG. Staring at it is the trap; channel arithmetic is the solve.

1. Open the PNG and split the RGB channels instead of eyeballing the plate.
2. Isolate green-dominant pixels: green clearly above red and blue.
3. Render only those pixels on a blank canvas.
4. The hidden text appears cleanly.

## Why it works

The message was drawn in one channel's dominance. Thresholding `g > r and g > b` separates signal from the red/green noise the plate is built from.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py challenge.png` (needs Pillow)

## Flag

`flag{RGB_1s_Not_Enough}`

## Lesson learned

When an image hides text, do math on channels before doing anything clever.
