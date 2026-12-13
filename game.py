"""Random-play Pentago on a 12x12 board made of four 6x6 quadrants.

Rules
-----
- The board is 12x12, split into four 6x6 quadrants:
      Q0 (rows 0-5, cols 0-5)   Q1 (rows 0-5, cols 6-11)
      Q2 (rows 6-11, cols 0-5)  Q3 (rows 6-11, cols 6-11)
- Agent plays X (1), the player plays O (-1). The agent moves first.
- A turn has two steps:
    1. Drop a marble on any empty cell.
    2. Rotate one quadrant 90 degrees (clockwise or counter-clockwise,
       the player chooses).
- Win = six of the same color in a row, column, or diagonal.
- Both sides pick their moves at random. The game ends when a player wins
  or the board is full (draw).
"""

import random
class Game:
    """A single random-play Pentago game."""

    def __init__(self):
        # Board constants
        self.SIZE = 18  # full board edge length
        self.QUADRANT = 6  # each quadrant edge length
        self.WIN = 6  # number in a row needed to win
        self.history = [        ]
        self.graded_history = [ ]

        # (row_offset, col_offset) for each of the four quadrants
        self.QUADRANTS = [
            (0, 0),  # Q0: top-left
            (0, 6),  # Q1: top-right
            (6, 0),  # Q2: bottom-left
            (6, 6),  # Q3: bottom-right
        ]

        # Agent = 1 (X), player = -1 (O)
        self.AGENT = 1
        self.PLAYER = -1
        self.EMPTY = 0

        self.board = [[self.EMPTY for _ in range(self.SIZE)] for _ in range(self.SIZE)]
        self.available = [(r, c) for r in range(self.SIZE) for c in range(self.SIZE)]
        self.winner = None
        self.finished = False
        self.turn = self.AGENT  # agent moves first

    def rotate_quadrant_clockwise(self, board, q):
        """Rotate quadrant q 90 degrees clockwise in place."""
        r0, c0 = self.QUADRANTS[q]
        # Read the 6x6 quadrant
        cells = [[board[r0 + r][c0 + c] for c in range(self.QUADRANT)]
                 for r in range(self.QUADRANT)]
        # Write it back rotated
        for r in range(self.QUADRANT):
            for c in range(self.QUADRANT):
                board[r0 + r][c0 + c] = cells[self.QUADRANT - 1 - c][r]

    def rotate_quadrant_counter_clockwise(self, board, q):
        """Rotate quadrant q 90 degrees counter-clockwise in place."""
        r0, c0 = self.QUADRANTS[q]
        cells = [[board[r0 + r][c0 + c] for c in range(self.QUADRANT)]
                 for r in range(self.QUADRANT)]
        for r in range(self.QUADRANT):
            for c in range(self.QUADRANT):
                board[r0 + r][c0 + c] = cells[c][self.QUADRANT - 1 - r]

    def check_win(self, board, player):
        """Return True if `player` has six in a row, column, or diagonal."""
        # Rows
        for r in range(self.SIZE):
            for c in range(self.SIZE - self.WIN + 1):
                if all(board[r][c + i] == player for i in range(self.WIN)):
                    return True
        # Columns
        for c in range(self.SIZE):
            for r in range(self.SIZE - self.WIN + 1):
                if all(board[r + i][c] == player for i in range(self.WIN)):
                    return True
        # Diagonals (top-left to bottom-right)
        for r in range(self.SIZE - self.WIN + 1):
            for c in range(self.SIZE - self.WIN + 1):
                if all(board[r + i][c + i] == player for i in range(self.WIN)):
                    return True
                # Anti-diagonals (top-right to bottom-left)
                if all(board[r + i][c + self.WIN - 1 - i] == player
                       for i in range(self.WIN)):
                    return True
        return False

    def reset(self):
        """Reset the game to its initial state."""
        self.board = [[self.EMPTY for _ in range(self.SIZE)] for _ in range(self.SIZE)]
        self.available = [(r, c) for r in range(self.SIZE) for c in range(self.SIZE)]
        self.winner = None
        self.finished = False
        self.turn = self.AGENT

    def random_move(self, player):
        """Pick a random empty cell, place a marble, then rotate a quadrant."""
        if self.finished:
            return False
        if not self.available:
            return False

        # 1. Place a marble on a random empty cell.
        row, col = random.choice(self.available)
        self.board[row][col] = player
        self.available.remove((row, col))

        # 2. Rotate a random quadrant in a random direction.
        q = random.randint(0, 3)
        if random.random() < 0.5:
            self.rotate_quadrant_clockwise(self.board, q)
        else:
            self.rotate_quadrant_counter_clockwise(self.board, q)

        # Check for a win after the full turn.
        if self.check_win(self.board, player):
            self.winner = player
            self.finished = True
        elif not self.available:
            self.winner = None  # draw
            self.finished = True

        # Switch turns.
        self.turn = -player
        return True

    def play(self):
        """Play a full game with both sides moving randomly. Returns winner."""
        while not self.finished:
            self.random_move(self.turn)
        return self.winner


if __name__ == "__main__":
    game = Game()
    wins = {game.AGENT: 0, game.PLAYER: 0, None: 0}
    for _ in range(10):
        game = Game()
        result = game.play()
        wins[result] += 1
    print(f"Agent wins: {wins[game.AGENT]}")
    print(f"Player wins: {wins[game.PLAYER]}")
    print(f"Draws:      {wins[None]}")