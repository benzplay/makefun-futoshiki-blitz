# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun bounty](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/benzplay/makefun-futoshiki-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/benzplay/makefun-futoshiki-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the make.fun bounty
[Futoshiki Blitz: Fastest Inequality Grid Solver](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989).

## How it works

`main.py` (Python 3, standard library only) solves a batch of up to
32 Futoshiki puzzles (N = 4..8). In grading it reads every
`/input/<id>.in` and writes `/output/<id>.out`; run by hand with no
`/input` files it reads stdin and writes stdout, so the public sample
works as `python3 main.py < sample.txt`.

Each cell keeps a bitmask domain. Static bounds come from the longest
inequality chains through the cell. A queue then propagates, through
empty cells as well as filled ones: singleton values are cleared from
row/column peers, and every `a < b` constraint forces `a` below `b`'s
current maximum and `b` above `a`'s current minimum. Hidden singles
(a value that fits in only one cell of a row or column) are forced
next, and search branches MRV-style on the smallest remaining domain.
Parsing is a single `map(int, data.split())` pass and output is joined
in one write per file.

## License

MIT. See [LICENSE](LICENSE).
