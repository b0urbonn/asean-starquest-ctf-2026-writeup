# Hyperion Aegis

- **Category:** Reverse Engineering
- **Result:** Solved

## Walkthrough

The stripped ELF validated a 32-character key through JIT-compiled mixed boolean-arithmetic expressions. Simplified symbolically, it was eight linear equations with a unique solution.

1. Triage `hyperion_sentinel`: stripped 64-bit ELF, 32-character key, MBA validation soup.
2. Lift and simplify the MBA expressions symbolically. Underneath: 8 linear equations over 32-bit words.
3. Determinant is odd, so the system is invertible modulo 2^32 and the solution is unique. Solve with wrapping 32-bit arithmetic.
4. Key: `HYP3R10N_AEGIS_J1T_MBA_SOLVER_99`. Run the binary with it.

## Why it works

MBA identities like `(x ^ y) + 2*(x & y) = x + y` collapse the soup into linear algebra. Obfuscation changes how code looks, not what it computes.

## PoC

Script: [`poc.py`](poc.py)

Usage: `python3 poc.py ./hyperion_sentinel`

## Flag

`AJCCBC{hyp3r10n_j1t_c0nstr41nts-cb7ea159e72dfa9a535bd140f02bffe6}`

## Lesson learned

Simplify first, solve second. The scary binary gets less scary.
