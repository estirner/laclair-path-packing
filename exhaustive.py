#!/usr/bin/env python3
"""Exact PP_{G,Q} for every connected graph on 2..NMAX vertices (nauty geng), each optimum certified exactly.
Also LaClair's worked examples. Writes certificates.json for the graphs whose PP is not in Z[1/2] and for
the examples (verified again by check.py with the standard library only). Needs scipy and geng."""
import json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
from multiprocessing import Pool
from fractions import Fraction as Fr
from pplp import graph6, solve

NMAX = int(os.environ.get("NMAX", "9"))
GENG = os.environ.get("GENG") or shutil.which("geng") or shutil.which("nauty-geng")
CONNECTED = {1: 1, 2: 1, 3: 2, 4: 6, 5: 21, 6: 112, 7: 853, 8: 11117, 9: 261080, 10: 11716571}  # OEIS A001349

def dyadic(q):
    d = q.denominator
    return d & (d - 1) == 0

def work(g6):
    n, edges = graph6(g6)
    val, x, y = solve(n, edges)
    return g6, val, x, y

def cert_json(n, edges, val, x, y):
    return {"n": n, "edges": edges, "PP": str(val), "x": [str(t) for t in x],
            "y": [[k[0], list(k[1]) if k[0] == "U" else k[1], str(v)] for k, v in sorted(y.items(), key=str)]}

def main():
    out, certs = [], {}
    out.append("# exhaustive.py output\n")
    out.append(f"geng: connected graphs on n vertices; PP_(G,Q) solved exactly (certified) for each\n")
    out.append("| n | connected graphs | denominators of PP_(G,Q) | not in Z[1/2] |")
    out.append("|---|---|---|---|")
    bad_all = []
    for n in range(2, NMAX + 1):
        g6s = subprocess.run([GENG, "-cq", str(n)], capture_output=True, text=True, check=True).stdout.split()
        assert len(g6s) == CONNECTED[n], (n, len(g6s))
        dens, bad = Counter(), []
        with Pool(4) as P:
            for g6, val, x, y in P.imap_unordered(work, g6s, chunksize=64):
                dens[val.denominator] += 1
                if not dyadic(val):
                    m, e = graph6(g6)
                    bad.append(g6)
                    certs[g6] = cert_json(m, e, val, x, y)
        out.append(f"| {n} | {len(g6s)} | {dict(sorted(dens.items()))} | {len(bad)} |")
        bad_all += sorted(bad)
    out.append("\nGraphs with PP_(G,Q) not in Z[1/2] (graph6, edges, PP):\n")
    for g6 in bad_all:
        c = certs[g6]
        out.append(f"- `{g6}`: {len(c['edges'])} edges {c['edges']}, PP = {c['PP']}")
    out.append("\nPP is additive over connected components (a constraint on a disconnected U is implied by the")
    out.append("constraints on its parts), so disconnected graphs on <= 9 vertices have PP in Z[1/2] as well.")
    # LaClair's worked examples (arXiv:2304.13299v2): the net (Fig. 1), Example 5.10 (Fig. 6), Example 6.3 (Fig. 7)
    ex = {"net (Fig. 1; Theorem E gives 9/2)": [(1, 2), (2, 3), (2, 4), (3, 4), (3, 5), (4, 6)],
          "Example 5.10 (paper: 12.5)": [(i, i + 1) for i in range(1, 12)] + [(13, 14), (1, 6), (7, 12), (4, 13), (10, 13)],
          "Example 6.3 (paper: 9)": [(1, 2), (2, 3), (2, 4), (3, 4), (3, 5), (4, 6), (5, 7), (6, 8), (7, 8), (7, 9), (8, 9), (9, 10)]}
    out.append("\nLaClair's examples:\n")
    for name, E in ex.items():
        E0 = sorted((a - 1, b - 1) for a, b in E)
        n = 1 + max(max(e) for e in E0)
        val, x, y = solve(n, E0)
        certs[name] = cert_json(n, E0, val, x, y)
        out.append(f"- {name}: PP = {val}")
    if os.environ.get("WRITE_CERTS"):
        json.dump(certs, open("certificates.json", "w"), indent=1, sort_keys=True)
    print("\n".join(out))

if __name__ == "__main__":
    main()
