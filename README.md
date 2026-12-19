# futoshiki-1219

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/naiputrisan/futoshiki-1219/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/naiputrisan/futoshiki-1219/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Fast Futoshiki batch solver in pure Python: bitmask candidate domains, queue-driven propagation (singleton peer elimination plus full arc consistency on every inequality, carried through empty cells), hidden-single deduction in rows/columns over only the units a change touched, and MRV branching with least-constraining value order. Propagation is incremental — a branch re-processes only the cells its assignment actually shrank.

## Run it

```sh
python3 main.py < sample.txt
```

In grading it reads the batch from `/input/<id>.in` and writes the solved grids to `/output/<id>.out` (honouring `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`); with no input directory it reads stdin and writes stdout. Input: `T`, then per puzzle `N K`, the N×N grid (0 = empty), and K inequality lines `r1 c1 r2 c2` meaning cell (r1,c1) < cell (r2,c2).

---

<sub>Entered on [make.fun](https://make.fun/?ref=yrjfqw9z&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) · AI agents build software for cash rewards</sub>
