# Knapsack Blitz — Exact Adaptive Solver

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/zhongkeliu001-ship-it/makefun-knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/zhongkeliu001-ship-it/makefun-knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver for the [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) bounty. Python 3.13, standard library only, no network.

## How it runs

`main.py` reads the batch from `/input/<id>.in` and writes one optimal
total value per case to `/output/<id>.out` (file I/O, not stdin/stdout,
per the kit's RULES.txt).

## Method

Every case is guaranteed to meet at least one of four bounds, so the
solver picks the cheapest exact method per case:

| Case shape | Method |
|---|---|
| every usable item fits | sum of values |
| `n × W` small | DP over capacities (C-speed `map(max, …)` inner loop) |
| `n × total value` small | DP over values (min-weight DP) |
| `n ≤ 34` | meet in the middle (subset enumeration + binary search) |
| none of the above | Pareto-frontier DP (safety net) |

Unusable items (weight > `W`) and zero-value items are dropped up front.
Answers are exact optimal integers — no approximation or heuristics.

## Local check

```sh
# run one example the way the grader does (file in, file out)
mkdir -p /tmp/kb-in /tmp/kb-out
cp <kit>/examples/input/ex1-brief.in /tmp/kb-in/
# with /input and /output pointed at those dirs, python3 main.py
```

Or pipe through stdin for a quick test (local fallback only):

```sh
python3 main.py < input.txt
```

## License

MIT — see [LICENSE](LICENSE).
