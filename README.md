[![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Nacre04/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Nacre04/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

# 64-Maze Blitz: Fastest Python Solver Wins

Entry for the make.fun bounty [64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142): a fast Python 3.13 exact shortest-path solver for 64 grid mazes. Free to enter; top 3 least CPU time share $2.00 USDC (1st $1.00, 2nd $0.60, 3rd $0.40).

## The solver

`main.py` (Python 3.13, standard library only) reads a batch of mazes from `/input/<id>.in` and writes one line per maze to `/output/<id>.out`: the minimum number of 4-directional steps from `S` to `E`, or `-1` if unreachable. Every hidden test must pass under 0.75 seconds; the fastest total CPU time wins.

Speed comes from three pieces, picked per maze:
- a flat `bytearray` grid padded with walls, so neighbours need no bounds checks and `S`/`E` are found with C-speed `bytes.find`;
- a bidirectional BFS (two deques, distance lists, smaller frontier first) that keeps the best meeting found and stops once no undiscovered path can beat it;
- a bitset BFS (one Python int per grid, a bit per cell, neighbours by shifts) for open grids, where it is several times faster than a plain BFS.

Measured locally (best of 7, CPU time, Python 3.12): **21 ms** on the kit practice test (40 mazes, ~212,000 cells), and **55 ms** wall end-to-end including interpreter start-up — against a reference BFS at ~47 ms CPU on the same test. Verified correct against a naive reference BFS on 5,000 random mazes of every kind (open, random, dense, rooms, serpentine, braided) plus 2,000 adversarial corridor-into-open-area mazes, and on all three public examples shipped in the kit.

```sh
python3 main.py
```
