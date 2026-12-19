# Covert Pixel Dispatcher

- **Category:** Steganography
- **Result:** Solved (steps not preserved)

## Walkthrough

Plain LSB extraction gave garbage, and that garbage was the tell: carrier pixels were selected in a PRNG-seeded order. Read in plain order, noise; read in the dispatcher's order, the message lines up.

1. Run plain LSB extraction in reading order. Garbage out.
2. That result tells me the carrier order is generated, not raster order: a PRNG-seeded pixel matrix selects the carriers.
3. Read payload bits in the dispatcher's generated order and decode.
4. Honest status: my notes keep the technique and the flag, but the seed, exact pixel order, and intermediate steps were not saved. I am not inventing them here, and there is no script for this one.

## Why it works

LSB stego security here was ordering, not encryption. Permuting carriers with a seeded PRNG makes naive extraction read noise.

## PoC

No runnable script for this one. No script. Exact seed/order were not preserved; reproducing needs the challenge files to recover the seeding scheme.

## Flag

`AJCCBC{prng_p1x3l_m4tr1x-aa502a8afd103b526bf8d3f8a8a8f663}`

## Lesson learned

Garbage in the wrong order is still a message. And save the seed next time.
