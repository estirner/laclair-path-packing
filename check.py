#!/usr/bin/env python3
"""Standard-library verification of every certificate in this repository.

1. certificates.json: for each graph, a rational primal x and dual y for LaClair's LP (4) with equal objectives,
   so the stated PP_{G,Q} is exact. In particular PP_{G,Q} = 23/3 for the six 9-vertex graphs found by
   exhaustive.py, which contradicts Conjecture 1.3(2) of arXiv:2304.13299v2 (PP_{G,Q} in Z[1/2]).
2. lowerbound.json: lct(J_{H11}) >= 15/2. Each listed monomial u x_i y_j comes with an explicit expression of
   u f_ij as a polynomial combination of the edge binomials f_e of H11 (so u f_ij is in J_G and u x_i y_j is in
   in_lex(J_G)); the weights lambda are feasible for Howald's LP of the ideal they generate, summing to 15/2.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
from pplp import graph6, exact_value

out = []
say = out.append
here = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ 1. LP certificates
certs = json.load(open(os.path.join(here, "certificates.json")))
say("# check.py output\n")
say("## 1. Exact LP certificates (certificates.json)\n")
non_dyadic = []
for name in sorted(certs):
    c = certs[name]
    n, edges = c["n"], [tuple(e) for e in c["edges"]]
    if name.startswith("H"):                       # graph6 names: the decoded graph must match
        assert graph6(name) == (n, sorted(edges)), name
    x = [Fr(t) for t in c["x"]]
    y = {(k, tuple(d) if k == "U" else d): Fr(v) for k, d, v in c["y"]}
    val = exact_value(n, edges, x, y)
    assert val is not None and val == Fr(c["PP"]), name
    d = val.denominator
    dy = d & (d - 1) == 0
    if not dy:
        non_dyadic.append(name)
    say(f"- {name}: n = {n}, {len(edges)} edges, PP_(G,Q) = {val} (certified){'' if dy else '   <-- not in Z[1/2]'}")
assert len(non_dyadic) == 6

H11 = "H?`DBRQ"
c = certs[H11]
say(f"\nH11 = graph6 `{H11}` (fewest edges among the six): edges {c['edges']}")
say("  optimal x: " + ", ".join(f"x{tuple(e)} = {t}" for e, t in zip(c["edges"], c["x"]) if t != "0"))
say("  dual y:    " + ", ".join(f"{'U=' + str(tuple(d)) if k == 'U' else 'deg(' + str(d) + ')'}: {v}" for k, d, v in c["y"]))

def rank(rows):
    rows = [[Fr(a) for a in r] for r in rows]
    rk, col, ncol = 0, 0, len(rows[0])
    while rk < len(rows) and col < ncol:
        piv = next((r for r in range(rk, len(rows)) if rows[r][col] != 0), None)
        if piv is None:
            col += 1
            continue
        rows[rk], rows[piv] = rows[piv], rows[rk]
        for r in range(len(rows)):
            if r != rk and rows[r][col] != 0:
                q = rows[r][col] / rows[rk][col]
                rows[r] = [a - q * b for a, b in zip(rows[r], rows[rk])]
        rk += 1; col += 1
    return rk

from pplp import constraints
E11 = [tuple(e) for e in c["edges"]]; x11 = [Fr(t) for t in c["x"]]
tight = [[1 if k in idx else 0 for k in range(len(E11))] for _, _, idx, rhs in constraints(c["n"], E11) if sum(x11[k] for k in idx) == rhs]
tight += [[1 if kk == k else 0 for kk in range(len(E11))] for k in range(len(E11)) if x11[k] == 0]
assert rank(tight) == len(E11)
say(f"  the tight constraints at x have rank {rank(tight)} = number of edges, so x is a vertex of the polytope of LP (4)")

# ------------------------------------------------------------------ 2. lower bound for lct(J_H11)
say("\n## 2. Lower bound lct(J_H11) >= lct(in_lex J_H11) >= 15/2 (lowerbound.json)\n")
lb = json.load(open(os.path.join(here, "lowerbound.json")))
n, E = graph6(lb["graph6"])
p = lb["labeling"]
REL = sorted(tuple(sorted((p[a], p[b]))) for a, b in E)
assert REL == sorted(tuple(e) for e in lb["relabeled_edges"])
EDGESET = set(REL)

def var(kind, v):            # index of x_v (0..n-1) and y_v (n..2n-1)
    return v if kind == "x" else n + v

def mono(vs):
    e = [0] * (2 * n)
    for k, v in vs:
        e[var(k, v)] += 1
    return tuple(e)

def padd(P, Q, c=1):
    R = dict(P)
    for m, a in Q.items():
        R[m] = R.get(m, 0) + c * a
    return {m: a for m, a in R.items() if a}

def pmul(P, Q):
    R = {}
    for m1, a1 in P.items():
        for m2, a2 in Q.items():
            m = tuple(u + w for u, w in zip(m1, m2))
            R[m] = R.get(m, 0) + a1 * a2
    return {m: a for m, a in R.items() if a}

def M(*vs):
    return {mono(vs): 1}

def f(a, b):                 # f_ab = x_a y_b - x_b y_a
    return padd(M(("x", a), ("y", b)), M(("x", b), ("y", a)), -1)

def combination(path, marks):
    """Return {edge: coefficient polynomial} with  prod(marks) * f_{path[0], path[-1]} = sum coef * f_edge.
    Uses x_k f_ij = x_i f_kj + x_j f_ik and y_k f_ij = y_i f_kj + y_j f_ik for the first interior vertex k."""
    i, j = path[0], path[-1]
    if len(path) == 2:
        return {(i, j): {mono([]): 1}}
    k, kind = path[1], marks[0]
    rest = combination(path[1:], marks[1:])                  # prod(marks[1:]) f_kj
    res = {}
    for e, cpoly in rest.items():
        res[e] = padd(res.get(e, {}), pmul(M((kind, i)), cpoly))
    others = {mono([(kk, vv) for kk, vv in zip(marks[1:], path[2:-1])]): 1}   # prod(marks[1:])
    res[(i, k)] = padd(res.get((i, k), {}), pmul(M((kind, j)), others))       # (i,k) is an edge of the path
    return res

def edge_poly(e):
    a, b = e
    return f(a, b)

total = Fr(0)
load = {}
for g in lb["generators"]:
    path = g["path"]; lam = Fr(g["lambda"]); i, j = path[0], path[-1]
    assert i < j and len(set(path)) == len(path)
    assert all(tuple(sorted((path[t], path[t + 1]))) in EDGESET for t in range(len(path) - 1))
    interior = path[1:-1]
    assert all(v < i or v > j for v in interior)
    marks = ["x" if v > j else "y" for v in interior]
    expected = sorted([["x", i], ["y", j]] + [[mk, v] for mk, v in zip(marks, interior)])
    assert sorted(g["monomial"]) == expected, g
    comb = combination(path, marks)
    lhs = pmul(M(*zip(marks, interior)), f(i, j))
    rhs = {}
    for e, cpoly in comb.items():
        assert tuple(sorted(e)) in EDGESET
        rhs = padd(rhs, pmul(cpoly, edge_poly(e)))
    assert lhs == rhs, path
    # lex-leading term of u f_ij is u x_i y_j because x_i > x_j for i < j
    assert lam > 0
    total += lam
    for k, v in g["monomial"]:
        load[(k, v)] = load.get((k, v), 0) + lam
assert all(l <= 1 for l in load.values())
assert total == Fr(lb["bound"]) == Fr(15, 2)
say(f"labeling (vertex -> label) {p}; lex order x_0 > ... > x_8 > y_0 > ... > y_8 on labels")
say(f"{len(lb['generators'])} monomials u x_i y_j with weight > 0; for each, u f_ij was written explicitly as a")
say("combination of edge binomials and checked as a polynomial identity, so u x_i y_j lies in in_lex(J_G).")
say(f"Howald weights: every variable carries total weight <= 1, and the weights sum to {total}.")
say("Hence lct(J_H11) >= lct(in_lex J_H11) >= 15/2 (semicontinuity of lct under Groebner degeneration; Howald).")

say("\n## 3. Conclusions\n")
say("- PP_(H11,Q) = 23/3 is not in Z[1/2]: Conjecture 1.3(2) of arXiv:2304.13299v2 fails.")
say("- LaClair, Cor. 3.14 with Prop. 3.9: lct(J_G) <= PP_(G,Q). With section 2: 15/2 <= lct(J_H11) <= 23/3.")
say("- So Conjecture 1.3(1) for H11 says lct(J_H11) = 23/3, which is not in Z[1/2]: (1) and 'lct(J_G) in Z[1/2]")
say("  for all G' cannot both hold.")
say("- An optimal vertex of the LP (4) for H11 is not half-integral (the optimum 23/3 is not in (1/2)Z).")
say("\nAll checks passed.")
print("\n".join(out))
