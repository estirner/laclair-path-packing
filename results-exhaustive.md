# exhaustive.py output

geng: connected graphs on n vertices; PP_(G,Q) solved exactly (certified) for each

| n | connected graphs | denominators of PP_(G,Q) | not in Z[1/2] |
|---|---|---|---|
| 2 | 1 | {1: 1} | 0 |
| 3 | 2 | {1: 2} | 0 |
| 4 | 6 | {1: 6} | 0 |
| 5 | 21 | {1: 21} | 0 |
| 6 | 112 | {1: 111, 2: 1} | 0 |
| 7 | 853 | {1: 849, 2: 4} | 0 |
| 8 | 11117 | {1: 11069, 2: 48} | 0 |
| 9 | 261080 | {1: 260441, 2: 633, 3: 6} | 6 |

Graphs with PP_(G,Q) not in Z[1/2] (graph6, edges, PP):

- `H?`DBRQ`: 11 edges [(0, 4), (0, 6), (0, 8), (1, 5), (1, 7), (1, 8), (2, 6), (2, 7), (3, 8), (4, 7), (6, 8)], PP = 23/3
- `H?`DBRR`: 12 edges [(0, 4), (0, 6), (0, 8), (1, 5), (1, 7), (1, 8), (2, 6), (2, 7), (3, 8), (4, 7), (6, 8), (7, 8)], PP = 23/3
- `H?`DEfh`: 13 edges [(0, 4), (0, 6), (0, 7), (0, 8), (1, 5), (1, 7), (1, 8), (2, 6), (2, 8), (3, 7), (4, 8), (6, 7), (7, 8)], PP = 23/3
- `H?`DEfi`: 13 edges [(0, 4), (0, 6), (0, 7), (0, 8), (1, 5), (1, 7), (1, 8), (2, 6), (2, 8), (3, 7), (4, 8), (6, 7), (6, 8)], PP = 23/3
- `H?`DEfj`: 14 edges [(0, 4), (0, 6), (0, 7), (0, 8), (1, 5), (1, 7), (1, 8), (2, 6), (2, 8), (3, 7), (4, 8), (6, 7), (6, 8), (7, 8)], PP = 23/3
- `H?`FAqR`: 12 edges [(0, 4), (0, 6), (0, 8), (1, 5), (1, 6), (1, 7), (2, 6), (3, 7), (3, 8), (4, 7), (6, 8), (7, 8)], PP = 23/3

PP is additive over connected components (a constraint on a disconnected U is implied by the
constraints on its parts), so disconnected graphs on <= 9 vertices have PP in Z[1/2] as well.

LaClair's examples:

- net (Fig. 1; Theorem E gives 9/2): PP = 9/2
- Example 5.10 (paper: 12.5): PP = 25/2
- Example 6.3 (paper: 9): PP = 9
