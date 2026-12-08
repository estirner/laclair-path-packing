#!/usr/bin/env python3
"""Lower bounds lct(J_G) >= lct(in_lex(J_G)) for the 9-vertex graph H11 (or G6=<graph6>), over all 9! labelings.

For a labeling, lex order x_1 > ... > x_n > y_1 > ... > y_n. For a simple path i = v_0, ..., v_r = j (i < j)
whose interior vertices are all < i or > j, the monomial u = prod_{v > j} x_v * prod_{v < i} y_v satisfies
u f_ij in J_G, with lex-leading term u x_i y_j (these are the monomials of Herzog-Hibi-Hreinsdottir-Kahle-Rauh).
lct of the monomial ideal they generate is Howald's LP; it is <= lct(in_lex J_G) <= lct(J_G).
Writes lowerbound.json (best labeling, with an exact certificate) when WRITE_CERTS is set. Needs scipy."""
import itertools, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
from fractions import Fraction as Fr
from multiprocessing import Pool
import numpy as np
from scipy.optimize import linprog
from pplp import graph6

H11 = os.environ.get("G6", "H?`DBRQ")   # any graph6 string; default H11

def path_gens(n, adj):
    gens = {}
    for i in range(n):
        stack = [(i, (i,))]
        while stack:
            v, path = stack.pop()
            for w in adj[v]:
                if w in path:
                    continue
                if w > i and all(k < i or k > w for k in path[1:]):
                    mono = frozenset([("x", i), ("y", w)] + [("x", k) for k in path[1:] if k > w] + [("y", k) for k in path[1:] if k < i])
                    if mono not in gens:
                        gens[mono] = path + (w,)
                stack.append((w, path + (w,)))
    mins = []
    for mono in sorted(gens, key=lambda m: (len(m), sorted(m))):
        if not any(h <= mono for h, _ in mins):
            mins.append((mono, gens[mono]))
    return mins

def howald(gens):
    vars_ = sorted({w for g, _ in gens for w in g})
    vi = {w: k for k, w in enumerate(vars_)}
    A = np.zeros((len(vars_), len(gens)))
    for c, (g, _) in enumerate(gens):
        for w in g:
            A[vi[w], c] = 1
    res = linprog(-np.ones(len(gens)), A_ub=A, b_ub=np.ones(len(vars_)), bounds=[(0, None)] * len(gens), method="highs")
    for D in (2, 3, 4, 6, 12, 24, 60, 120, 840, 10 ** 6):
        lam = [Fr(v).limit_denominator(D) for v in res.x]
        dual = [Fr(-v).limit_denominator(D) for v in res.ineqlin.marginals]
        if min(lam) < 0 or min(dual) < 0:
            continue
        if any(sum(lam[c] for c in range(len(gens)) if w in gens[c][0]) > 1 for w in vars_):
            continue
        if any(sum(dual[vi[w]] for w in g) < 1 for g, _ in gens):
            continue
        if sum(lam) == sum(dual):
            return sum(lam), lam
    raise RuntimeError("no certificate")

N, EDGES = graph6(H11)

def work(p):
    adj = [[] for _ in range(N)]
    for a, b in EDGES:
        adj[p[a]].append(p[b]); adj[p[b]].append(p[a])
    gens = path_gens(N, adj)
    val, lam = howald(gens)
    return val, p

def main():
    best, bestp, vals = Fr(0), None, Counter()
    with Pool(4) as P:
        for val, p in P.imap_unordered(work, itertools.permutations(range(N)), chunksize=256):
            vals[val] += 1
            if val > best or (val == best and p < bestp):
                best, bestp = val, p
    print("# lexsearch.py output\n")
    print(f"H11 = {H11}, edges {EDGES}")
    print(f"labelings: {sum(vals.values())}")
    print(f"best lex lower bound lct(in_lex J_G) >= {best}; first labeling attaining it (vertex -> label): {bestp}")
    print("largest values and how many labelings give them:", [(str(v), c) for v, c in sorted(vals.items())[-4:]])
    if os.environ.get("WRITE_CERTS"):
        adj = [[] for _ in range(N)]
        for a, b in EDGES:
            adj[bestp[a]].append(bestp[b]); adj[bestp[b]].append(bestp[a])
        gens = path_gens(N, adj)
        val, lam = howald(gens)
        json.dump({"graph6": H11, "labeling": list(bestp), "relabeled_edges": sorted(tuple(sorted((bestp[a], bestp[b]))) for a, b in EDGES),
                   "bound": str(val),
                   "generators": [{"path": list(path), "monomial": sorted(list(m)), "lambda": str(l)} for (m, path), l in zip(gens, lam) if l]},
                  open("lowerbound.json", "w"), indent=1)

if __name__ == "__main__":
    main()
