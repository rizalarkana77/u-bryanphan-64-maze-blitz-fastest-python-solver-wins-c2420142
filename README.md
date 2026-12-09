# 64-Maze Blitz: Fastest Python Solver Wins

[![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rizalarkana77/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rizalarkana77/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Entry for the make.fun bounty
[64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142):
read a batch of up to 64 grid mazes from `/input/<id>.in`, write the
4-directional BFS distance from `S` to `E` (or `-1`) per maze to
`/output/<id>.out`, under 0.75 s per test.

## Approach

- **Bitset BFS (default).** Each maze stays as raw bytes including its LF
  row terminators. Translating open cells to `'1'` and walls/LFs to `'0'`
  and parsing that as a binary integer — both C-speed operations — yields
  one bit per cell, with the LF acting as a guard column so horizontal
  shifts never wrap between rows. One BFS layer is then a few big-int
  shifts/ORs/ANDs executed in C, which is several times faster than a
  per-cell Python loop on open, random, room, cave and pocket mazes.
- **Corridor fallback.** Bitset layers cost the same however narrow the
  frontier is, so serpentine/perfect mazes with answers in the thousands
  are far cheaper with a plain flat BFS (one list of ints, unrolled
  neighbours, LF guard column, no coordinate pairs). Corridor mazes are
  recognised early — open density below 0.65 and at most 64 visited cells
  after 32 layers (dense random mazes grow several times faster and stay
  on the bitset path) — with a second growth check at layer 128 for a
  corridor entered after an open start. Switching restarts the plain
  solver, cheaper than converting the visited bitset to per-cell state.
- **File I/O exactly as graded:** the only `.in` file in `/input` is read
  and the matching `.out` written to `/output`; stdin/stdout are used only
  when `/input` has no `.in` file, so the public sample check also passes.

## Sample

```text
2
4 5
S.#..
..#..
.#..E
.....
3 3
S#E
###
...
```

Output:

```text
8
-1
```

## License

MIT — see [LICENSE](LICENSE).
