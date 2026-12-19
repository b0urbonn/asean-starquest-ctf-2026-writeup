# Echo KEM

- **Category:** Cryptography
- **Result:** Solved

## Walkthrough

The post-quantum-looking KEM was LWE with a biased secret, `s = 40 + t`, t small and ternary. Remove the bias and the secret becomes a short vector LLL can pull out.

1. Read parameters from `public_data.json`: q = 12289, n = 32, m = 40. Secret is biased: `s = 40 + t`.
2. Remove the bias: `bp = (b - A*40) mod q`, so `bp = A*t + e` with everything small.
3. Build the Kannan embedding (q-rows, t-rows weighted by 2, embedding row weighted by 3) so t is an unusually short vector, then LLL-reduce (delta 0.99).
4. Take the short vector with embedding entry +/-3 and t entries in {-1,0,1}; verify max |e| <= 2. That is t.
5. Reconstruct `s = 40 + t`, decapsulate, decrypt the flag.

## Why it works

LWE hardness assumes a uniform secret. A known bias centers the secret near a known point, and lattice reduction finds the small remainder.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py public_data.json` (needs numpy; LLL included)

## Flag

`AJCCBC{lll_sh0rt_v3ct0r_lwe_brk-5a5c640312c6ee24db460c9dab89f99a}`

## Lesson learned

Good crypto used badly still falls. Check the usage before fearing the algorithm.
