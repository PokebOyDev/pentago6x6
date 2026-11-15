# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working in this repository.

## Project

A self-contained Python implementation of **Pentago** on a 12x12 board made of four 6x6 quadrants. The single source file is `game.py`. It is a milestone version where both the agent (X, `AGENT = 1`) and the player (O, `PLAYER = -1`) move randomly; the game ends on win or draw. The agent moves first.

## Architecture

- **Board model**: `SIZE = 12`, split into four `QUADRANT = 6` quadrants at offsets `QUADRANTS = [(0,0), (0,6), (6,0), (6,6)]`. A turn consists of (1) dropping a marble on any empty cell, then (2) rotating one quadrant 90° clockwise or counter-clockwise (player's choice).
- **Win check**: `check_win()` scans rows, columns, and both diagonal directions for six in a row of the given player (`WIN = 6`).
- **`Game` class** (`game.py:88`): holds `board`, `available` (list of empty cells), `winner`, `finished`, and `turn`. Key methods:
  - `reset()` — restore initial state.
  - `random_move(player)` — pick a random empty cell, place a marble, rotate a random quadrant in a random direction, then check for win/draw. Switches turns.
  - `play()` — run a full game, returns the winner (`AGENT`, `PLAYER`, or `None` for draw).
- **Rotation functions**: `rotate_quadrant_clockwise` / `rotate_quadrant_counter_clockwise` rotate a quadrant in place by reading the 6x6 sub-grid and writing it back rotated.

## Commands

- Run the smoke test (play 10 random games and print results):
  ```
  python game.py
  ```
- Run a single game and inspect the board:
  ```
  python -c "from game import Game; g = Game(); print(g.play())"
  ```
- No test framework, linter, or build system is configured yet. There are no dependencies beyond the Python standard library (`random`).

## Development notes

- Future work will likely replace the random move policy with an AI (e.g., minimax/alpha-beta over the 12x12 board with quadrant rotations). The `Game` class and `random_move` are the obvious integration points to modify.
- `available` is a list; `random_move` removes from it with `.remove()`. For a search-based agent this should be replaced with a faster structure (e.g., a set or a fresh list per search).
- Win-check runs in O(SIZE^2) after every move; acceptable for random play but expensive for deep search — consider incremental updates.