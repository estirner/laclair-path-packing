#!/usr/bin/env python3
"""Lower bounds for lct(J_H11) from generic weight orders (not only lex), by seeded random search.

For any simple path i = v_0, ..., v_r = j in H11 and ANY choice of a mark x_v or y_v for each interior vertex v,
the product u of the marks satisfies u f_ij in J_G (by x_k f_ij = x_i f_kj + x_j f_ik and
y_k f_ij = y_i f_kj + y_j f_ik). For a generic weight w on the 18 variables, the w-leading terms of all these
binomials lie in in_w(J_G); Howald's LP on them is a lower bound for lct(in_w J_G) <= lct(J_G).
This script draws random weights, improves each by a random local search, and reports the best value found.
Values come from a floating LP and are rounded to fractions with denominator <= 1000; they are reported, not
certified (the certified bound 15/2 is in lowerbound.json). Needs numpy and scipy."""
import itertools, os, sys
from collections import Counter
from fractions import Fraction as Fr
from multiprocessing import Pool
import numpy as np
from scipy.optimize import linprog

N = 9
E = [(0, 4), (0, 6), (0, 8), (1, 5), (1, 7), (1, 8), (2, 6), (2, 7), (3, 8), (4, 7), (6, 8)]   # H11 = H?`DBRQ
SEEDS = int(os.environ.get("SEEDS", "4"))
STARTS = int(os.environ.get("STARTS", "1000"))
STEPS = 60

adj = [[] for _ in range(N)]
for a, b in E:
    adj[a].append(b); adj[b].append(a)
paths = []
for s in range(N):
    st = [(s, (s,))]
    while st:
        v, p = st.pop()
        for w in adj[v]:
            if w not in p:
                if s < w:
                    paths.append(p + (w,))
                st.append((w, p + (w,)))
BINS = set()
for p in paths:
    i, j, inter = p[0], p[-1], p[1:-1]
    for marks in itertools.product((0, 1), repeat=len(inter)):
        u = 0
        for m, v in zip(marks, inter):
            u |= 1 << (v if m == 0 else N + v)          # bit v: x_v, bit N+v: y_v
        BINS.add((u | 1 << i | 1 << (N + j), u | 1 << j | 1 << (N + i)))
BINS = sorted(BINS)
A1 = np.array([[t[0] >> k & 1 for k in range(2 * N)] for t in BINS], dtype=float)
A2 = np.array([[t[1] >> k & 1 for k in range(2 * N)] for t in BINS], dtype=float)

def value(w):
    lead = {BINS[k][0] if a > b else BINS[k][1] for k, (a, b) in enumerate(zip(A1 @ w, A2 @ w))}
    mins = []
    for m in sorted(lead, key=lambda m: (bin(m).count("1"), m)):
        if not any(h & m == h for h in mins):
            mins.append(m)
    A = np.array([[m >> k & 1 for m in mins] for k in range(2 * N)], dtype=float)
    r = linprog(-np.ones(len(mins)), A_ub=A, b_ub=np.ones(2 * N), bounds=[(0, None)] * len(mins), method="highs")
    return Fr(-r.fun).limit_denominator(1000)

def run(seed):
    rng = np.random.default_rng(seed)
    finals = Counter()
    for _ in range(STARTS):
        w = rng.standard_normal(2 * N); v = value(w); step = 0.5
        for _ in range(STEPS):
            w2 = w + step * rng.standard_normal(2 * N); v2 = value(w2)
            if v2 >= v:
                w, v = w2, v2
            else:
                step *= 0.97
        finals[v] += 1
    return seed, finals

if __name__ == "__main__":
    print("# weightsearch.py output\n")
    print(f"H11 edges {E}")
    print(f"simple paths i..j (i < j): {len(paths)}; binomials u f_ij over all markings: {len(BINS)}")
    total = Counter()
    with Pool(4) as P:
        for seed, finals in sorted(P.map(run, range(SEEDS))):
            total += finals
            print(f"seed {seed}: {STARTS} starts x {STEPS} local steps, best {max(finals)}")
    print("final values after local search (value: count):", {str(k): c for k, c in sorted(total.items())})
    print(f"best lower bound found: {max(total)}")
