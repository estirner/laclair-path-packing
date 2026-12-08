"""LaClair's fractional path packing LP (arXiv:2304.13299, linear program (4)) with exact certificates.

PP_{G,Q} = max sum_e x_e  subject to  x >= 0,
           sum_{e in E(G[U])} x_e <= |U| - 1  for every U with |U| >= 2,
           sum_{e incident to v} x_e <= 2     for every vertex v.
An optimum is certified by a rational primal x and a rational dual y >= 0 (one entry per constraint)
with equal objective values; exact_value() checks this with Fractions only."""
from fractions import Fraction as Fr


def graph6(s):
    """Decode a graph6 string (n <= 62) into (n, sorted edge list); networkx/nauty bit order."""
    data = [ord(c) - 63 for c in s.strip()]
    n, bits = data[0], []
    for d in data[1:]:
        bits += [(d >> k) & 1 for k in range(5, -1, -1)]
    edges, t = [], 0
    for j in range(1, n):
        for i in range(j):
            if bits[t]:
                edges.append((i, j))
            t += 1
    return n, sorted(edges)


def constraints(n, edges):
    """Rows as (kind, data, edge-index list, rhs); kind 'U' (data = vertex set) or 'v' (data = vertex)."""
    rows = []
    for mask in range(1 << n):
        if bin(mask).count("1") < 2:
            continue
        idx = [k for k, (a, b) in enumerate(edges) if mask >> a & 1 and mask >> b & 1]
        if idx:
            rows.append(("U", tuple(v for v in range(n) if mask >> v & 1), idx, bin(mask).count("1") - 1))
    for v in range(n):
        idx = [k for k, (a, b) in enumerate(edges) if v in (a, b)]
        if idx:
            rows.append(("v", v, idx, 2))
    return rows


def exact_value(n, edges, x, ydict):
    """x: list of Fractions (one per edge). ydict: {('U', vertices) or ('v', v): Fraction}.
    Returns the common objective value if (x, y) is a primal/dual optimal pair, else None."""
    if any(xi < 0 for xi in x) or any(yi < 0 for yi in ydict.values()):
        return None
    rows = constraints(n, edges)
    for kind, data, idx, rhs in rows:
        if sum(x[k] for k in idx) > rhs:
            return None
    cover = [Fr(0)] * len(edges)
    dual_obj = Fr(0)
    keys = {(kind, data): (idx, rhs) for kind, data, idx, rhs in rows}
    for key, yi in ydict.items():
        if yi == 0:
            continue
        idx, rhs = keys[key]
        dual_obj += yi * rhs
        for k in idx:
            cover[k] += yi
    if any(c < 1 for c in cover):
        return None
    primal_obj = sum(x)
    return primal_obj if primal_obj == dual_obj else None


def solve(n, edges):
    """Exact PP_{G,Q} with a certificate. Uses scipy's HiGHS for a floating solution, then rounds it to
    small-denominator rationals and accepts only if exact_value() certifies optimality."""
    import numpy as np
    from scipy.optimize import linprog
    if not edges:
        return Fr(0), [], {}
    rows = constraints(n, edges)
    A = np.zeros((len(rows), len(edges)))
    for r, (_, _, idx, _) in enumerate(rows):
        A[r, idx] = 1
    b = np.array([rhs for _, _, _, rhs in rows], dtype=float)
    res = linprog(-np.ones(len(edges)), A_ub=A, b_ub=b, bounds=[(0, None)] * len(edges), method="highs")
    assert res.status == 0
    for D in (2, 4, 6, 8, 12, 24, 60, 120, 840, 10 ** 6):
        x = [Fr(v).limit_denominator(D) for v in res.x]
        y = {(kind, data): Fr(-v).limit_denominator(D) for (kind, data, _, _), v in zip(rows, res.ineqlin.marginals)}
        val = exact_value(n, edges, x, y)
        if val is not None:
            return val, x, {k: v for k, v in y.items() if v}
    raise RuntimeError(f"no exact certificate found for {n} {edges}")
