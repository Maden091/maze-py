[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Maden091/maze-py/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Maden091/maze-py/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

# Maze Shortest Path (Python 3.13)

Fast Python 3.13 standard-library solver for 4-directional shortest paths across multi-maze ASCII grid files.

## What It Does

Reads one or more rectangular mazes composed of `#` (wall), `.` (open), `S` (start), and `E` (exit), and outputs the minimum number of 4-directional moves (up, down, left, right) from `S` to `E` for each maze, or `-1` if no path exists. Movement never wraps across grid edges.

## Input and Output Format

- **Input**: One or more rectangular grids separated by a single empty line (`\n\n`), no blank line before the first or after the last maze, LF line endings only, no header or dimension lines. Each grid has `R >= 1` rows of `C >= 1` characters (`R * C >= 2`), with exactly one `S` and one `E`. Grids may lack an outer wall border.
- **Output**: One plain decimal integer per line, in input order: the shortest step count (`>= 1`) or `-1` when unreachable. No blank lines, leading spaces, signs, or leading zeros.

## Algorithm

- **Minimal startup and binary I/O**: Uses only `os` and `sys`, reading and writing raw bytes directly.
- **Fast C-level parsing and exact shortcuts**: Splits grids on `b"\n\n"`, locates `S` and `E` with `bytes.find`, and resolves single-row (`R == 1`), single-column (`C == 1`), adjacent (`dist == 1`), and unobstructed 0-turn/1-turn Manhattan L-paths (covering wall-free, bordered-open, and many sparse grids in `O(R + C)` bytes) without allocating a search grid.
- **Padded flat grid + asymmetric bidirectional level-by-level BFS**: Maps each maze into a zero-padded flat `bytearray` with stride `C + 1` so embedded newline bytes and top/bottom padding rows act as walls, eliminating bounds and row-wrap checks. Uses asymmetric marks (`1` for the `S` frontier, `46` for `.`, and `69`/`'E'` reused in-place for the `E` frontier) so the `S` frontier filters all walls and self-visited cells with a single `v >= 46` check, expands the smaller frontier level by level with a tight single-cell corridor fast-forward loop when a frontier has size 1, and returns immediately on first contact or frontier exhaustion.

## Running

### Local (stdin to stdout)

```bash
python3 -P -s main.py < input.in
```

### Grader-Style Directory I/O

If `MAKEFUN_INPUT_DIR` is set to an existing directory, the program reads every `*.in` file inside it and writes matching `*.out` files to `MAKEFUN_OUTPUT_DIR` (defaulting to `/output`). Otherwise, if `/input` is a directory, it processes `/input/*.in` into `MAKEFUN_OUTPUT_DIR` or `/output`. If neither directory exists, it falls back to stdin/stdout.

```bash
MAKEFUN_INPUT_DIR=/tmp/in MAKEFUN_OUTPUT_DIR=/tmp/out python3 -P -s main.py
```

## Local Benchmarks

Measured locally on Python 3.12.3 using `python3 -P -s main.py` in grader-style directory I/O mode (`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` under `/tmp`, `cwd=/tmp`, stdin closed). Values are median wall-clock seconds across 3 runs per test (including Python startup and file I/O):

| Local test case | Cells | Answer | Median time (local) |
| --- | ---: | ---: | ---: |
| Open unbordered `550x550` | 302,500 | 1098 | 0.0296 s |
| Bordered open `550x550` | 302,500 | 1094 | 0.0301 s |
| Random walls 25% `550x550` | 302,500 | 307 | 0.0500 s |
| Serpentine corridor `551x550` | 303,050 | 152074 | 0.0793 s |
| Perfect DFS maze `551x551` | 303,601 | 23512 | 0.0540 s |
| Diagonal-blocked unreachable `550x550` | 302,500 | -1 | 0.1159 s |
| Composite 10-maze file | 318,000 | 10/10 verified | 0.0619 s |
| **Total (7 large local tests)** | **~2.13M** | **All verified** | **0.4207 s** |

## Credits and License

Built with AI assistance (Antigravity / Gemini). Released under the [MIT License](LICENSE).
