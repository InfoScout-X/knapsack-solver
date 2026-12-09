[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/InfoScout-X/knapsack-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/InfoScout-X/knapsack-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# 0/1 Knapsack Blitz — exact solver

`main.py` (Python 3.13, standard library only) reads a batch of 0/1 knapsack
cases from `/input/<id>.in` and writes one maximum-value answer per case to
`/output/<id>.out`.

Per case it picks the cheapest exact method for the bounds the case meets
(see `RULES.txt` in the kit):

- nothing usable, or `W == 0` → `0`;
- every usable item fits → sum of values;
- `n <= 30` and meet-in-the-middle is cheaper than either DP → MITM, with
  each half pruned to its Pareto frontier as it is built, then combined by
  binary search;
- otherwise DP over capacities (`n*W <= n*sumV`) or DP over values, with
  list-comprehension inner loops (C speed).

A Pareto-frontier fallback covers cases that meet none of the four bounds
(the rules guarantee this never happens on a valid test).

## Test

`../tests/test_solver.py` (kept outside this repo) cross-checks the solver
against brute force (410 random/edge cases), the 4 public examples, and
generated cases shaped like all 10 hidden tests in `RULES.txt`, using
independent oracles. All green on 2026-12-09.
