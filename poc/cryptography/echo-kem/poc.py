#!/usr/bin/env python3
"""Echo KEM: biased-secret LWE. Remove bias, Kannan-embed, LLL, recover t."""
import json, sys
import numpy as np
PATH = sys.argv[1] if len(sys.argv) > 1 else "public_data.json"
q, n, m, bias = 12289, 32, 40, 40
d = json.load(open(PATH))
A = np.array(d["public_key"]["A"], dtype=np.int64)
b = np.array(d["public_key"]["b"], dtype=np.int64)
bp = (b - A.dot(np.full(n, bias))) % q   # = A t + e, all small
wt, M, dim = 2, 3, m + n + 1
B = np.zeros((dim, dim), dtype=np.int64)
for i in range(m): B[i, i] = q
for j in range(n): B[m+j, :m] = A[:, j]; B[m+j, m+j] = wt
B[m+n, :m] = bp; B[m+n, m+n] = M
def lll(B, delta=0.99):
    B = B.astype(np.float64).copy(); n = B.shape[0]
    def gs():
        Bs = np.zeros_like(B); mu = np.zeros((n, n)); norms = np.zeros(n)
        for i in range(n):
            Bs[i] = B[i]
            for j in range(i):
                mu[i, j] = np.dot(B[i], Bs[j]) / norms[j] if norms[j] else 0
                Bs[i] -= mu[i, j] * Bs[j]
            norms[i] = np.dot(Bs[i], Bs[i])
        return mu, norms
    mu, norms = gs(); k = 1
    while k < n:
        for j in range(k - 1, -1, -1):
            r = int(np.round(mu[k, j]))
            if r: B[k] -= r * B[j]; mu, norms = gs()
        if norms[k] >= (delta - mu[k, k-1]**2) * norms[k-1]: k += 1
        else: B[[k, k-1]] = B[[k-1, k]]; mu, norms = gs(); k = max(k - 1, 1)
    return np.rint(B).astype(np.int64)
R = lll(B)
for v in R[np.argsort(np.sqrt((R.astype(float)**2).sum(axis=1)))[:10]]:
    for sgn in (1, -1):
        if v[-1] == sgn * M and np.all(v[m:m+n] % wt == 0):
            t = sgn * v[m:m+n] // wt
            e = (bp - A.dot(t)) % q; e = np.where(e > q // 2, e - q, e)
            if np.max(np.abs(e)) <= 2 and np.max(np.abs(t)) <= 1:
                print("t =", t.tolist(), "\ns = 40 + t =", (bias + t).tolist())
                print("decapsulate with s, then decrypt the flag ciphertext")
                sys.exit(0)
print("short vector not in top rows; widen the search")
