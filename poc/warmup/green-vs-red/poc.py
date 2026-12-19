#!/usr/bin/env python3
"""Render only green-dominant pixels; the hidden text appears."""
import sys
from PIL import Image
IMG = sys.argv[1] if len(sys.argv) > 1 else "challenge.png"
im = Image.open(IMG).convert("RGB")
mask = Image.new("L", im.size, 0)
px, mp = im.load(), mask.load()
for y in range(im.height):
    for x in range(im.width):
        r, g, b = px[x, y]
        if g > r and g > b: mp[x, y] = 255
mask.save("green_only.png")
print("wrote green_only.png - read the text off it")
