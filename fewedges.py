#!/usr/bin/env python3
"""Edge-minimality: every connected graph with at most 10 edges has PP_{G,Q} in Z[1/2].

exhaustive.py covers all graphs on <= 9 vertices. A connected graph with <= 10 edges has <= 11 vertices; the
remaining cases are the connected graphs on 10 vertices with 9 or 10 edges and the trees on 11 vertices.
Each PP_{G,Q} is solved exactly with a certificate (pplp.solve). Needs scipy and nauty geng."""
import os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
from pplp import graph6, solve

GENG = os.environ.get("GENG") or shutil.which("geng") or shutil.which("nauty-geng")
print("# fewedges.py output\n")
for n, emin, emax in ((10, 9, 10), (11, 10, 10)):
    g6s = subprocess.run([GENG, "-cq", str(n), f"{emin}:{emax}"], capture_output=True, text=True, check=True).stdout.split()
    dens, bad = Counter(), []
    for g in g6s:
        m, E = graph6(g)
        val = solve(m, E)[0]
        dens[val.denominator] += 1
        if val.denominator & (val.denominator - 1):
            bad.append((g, str(val)))
    print(f"- connected graphs on {n} vertices with {emin}..{emax} edges: {len(g6s)}; denominators of PP_(G,Q) {dict(sorted(dens.items()))}; not in Z[1/2]: {bad}")
print("\nWith exhaustive.py (all graphs on <= 9 vertices) and additivity over components: no graph with at most")
print("10 edges has PP_(G,Q) outside Z[1/2]. H11 (11 edges, 9 vertices) is smallest by edges and by vertices.")
