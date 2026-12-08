# check.py output

## 1. Exact LP certificates (certificates.json)

- Example 5.10 (paper: 12.5): n = 14, 16 edges, PP_(G,Q) = 25/2 (certified)
- Example 6.3 (paper: 9): n = 10, 12 edges, PP_(G,Q) = 9 (certified)
- H?`DBRQ: n = 9, 11 edges, PP_(G,Q) = 23/3 (certified)   <-- not in Z[1/2]
- H?`DBRR: n = 9, 12 edges, PP_(G,Q) = 23/3 (certified)   <-- not in Z[1/2]
- H?`DEfh: n = 9, 13 edges, PP_(G,Q) = 23/3 (certified)   <-- not in Z[1/2]
- H?`DEfi: n = 9, 13 edges, PP_(G,Q) = 23/3 (certified)   <-- not in Z[1/2]
- H?`DEfj: n = 9, 14 edges, PP_(G,Q) = 23/3 (certified)   <-- not in Z[1/2]
- H?`FAqR: n = 9, 12 edges, PP_(G,Q) = 23/3 (certified)   <-- not in Z[1/2]
- net (Fig. 1; Theorem E gives 9/2): n = 6, 6 edges, PP_(G,Q) = 9/2 (certified)

H11 = graph6 `H?`DBRQ` (fewest edges among the six): edges [[0, 4], [0, 6], [0, 8], [1, 5], [1, 7], [1, 8], [2, 6], [2, 7], [3, 8], [4, 7], [6, 8]]
  optimal x: x(0, 4) = 1, x(0, 6) = 2/3, x(0, 8) = 1/3, x(1, 5) = 1, x(1, 7) = 2/3, x(1, 8) = 1/3, x(2, 6) = 1, x(2, 7) = 1, x(3, 8) = 1, x(4, 7) = 1/3, x(6, 8) = 1/3
  dual y:    U=(0, 2, 4, 6, 7): 1/3, U=(0, 4): 1/3, U=(1, 5): 2/3, U=(2, 6): 1/3, U=(3, 8): 1/3, deg(0): 1/3, deg(1): 1/3, deg(6): 1/3, deg(7): 2/3, deg(8): 2/3
  the tight constraints at x have rank 11 = number of edges, so x is a vertex of the polytope of LP (4)

## 2. Lower bound lct(J_H11) >= lct(in_lex J_H11) >= 15/2 (lowerbound.json)

labeling (vertex -> label) [0, 7, 5, 2, 1, 8, 4, 6, 3]; lex order x_0 > ... > x_8 > y_0 > ... > y_8 on labels
9 monomials u x_i y_j with weight > 0; for each, u f_ij was written explicitly as a
combination of edge binomials and checked as a polynomial identity, so u x_i y_j lies in in_lex(J_G).
Howald weights: every variable carries total weight <= 1, and the weights sum to 15/2.
Hence lct(J_H11) >= lct(in_lex J_H11) >= 15/2 (semicontinuity of lct under Groebner degeneration; Howald).

## 3. Conclusions

- PP_(H11,Q) = 23/3 is not in Z[1/2]: Conjecture 1.3(2) of arXiv:2304.13299v2 fails.
- LaClair, Cor. 3.14 with Prop. 3.9: lct(J_G) <= PP_(G,Q). With section 2: 15/2 <= lct(J_H11) <= 23/3.
- So Conjecture 1.3(1) for H11 says lct(J_H11) = 23/3, which is not in Z[1/2]: (1) and 'lct(J_G) in Z[1/2]
  for all G' cannot both hold.
- An optimal vertex of the LP (4) for H11 is not half-integral (the optimum 23/3 is not in (1/2)Z).

All checks passed.
