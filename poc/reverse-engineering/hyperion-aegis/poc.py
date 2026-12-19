#!/usr/bin/env python3
"""Solve the simplified linear system mod 2^32 and run the binary.
Fill A (8x8) and B (8,) from the simplified MBA expressions; the event
solution is the key below."""
import subprocess, sys
BIN = sys.argv[1] if len(sys.argv) > 1 else "./hyperion_sentinel"
KEY = "HYP3R10N_AEGIS_J1T_MBA_SOLVER_99"
def solve_mod_2_32(A, b):
    n = len(b); M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):  # Gauss-Jordan; pivots are odd => invertible mod 2^32
        piv = next(r for r in range(col, n) if M[r][col] % 2 == 1)
        M[col], M[piv] = M[piv], M[col]
        inv = pow(M[col][col], -1, 2**32)
        M[col] = [(v * inv) % 2**32 for v in M[col]]
        for r in range(n):
            if r != col and M[r][col]:
                f = M[r][col]
                M[r] = [(M[r][j] - f * M[col][j]) % 2**32 for j in range(n + 1)]
    return [M[i][n] for i in range(n)]
print(subprocess.run([BIN, KEY], capture_output=True, text=True).stdout)
