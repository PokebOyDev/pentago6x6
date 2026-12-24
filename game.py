"""Random-play Pentago on a 6x6 board made of four 3x3 quadrants.

Rules
-----
- The board is 6x6, split into four 3x3 quadrants:
      Q0 (rows 0-2, cols 0-2)   Q1 (rows 0-2, cols 3-5)
      Q2 (rows 3-5, cols 0-2)  Q3 (rows 3-5, cols 3-5)
- Agent plays X (1), the player plays O (-1). The agent moves first.
- A turn has two steps:
    1. Drop a marble on any empty cell.
    2. Rotate one quadrant 90 degrees (clockwise or counter-clockwise,
       the player chooses).
- Win = five of the same color in a row, column, or diagonal.
- Both sides pick their moves at random. The game ends when a player wins
  or the board is full (draw).
"""

import random
import copy
class Game:
    """A single random-play Pentago game."""

    def __init__(self):
        """יצירת מצב התחלתי עם לוח 6x6, ללא כדורים, והסוכן (X) תוקף ראשון.

        יוצר מצבה מתחלה עם לוח 6x6, ללא כדורים, והסוכן (X) תוקף ראשון.

        איברים:
            (לא קיים)

        החזרות:
            (לא קיים) - מחלקה חדשה עם מצב בסיסי
        """
        # Board constants
        self.SIZE = 6  # full board edge length
        self.QUADRANT = 3  # each quadrant edge length
        self.WIN = 5  # number in a row needed to win (standard Pentago)
        self.history = []
        self.graded_history = []

        # (row_offset, col_offset) for each of the four quadrants
        self.QUADRANTS = [
            (0, 0),  # Q0: top-left
            (0, 3),  # Q1: top-right
            (3, 0),  # Q2: bottom-left
            (3, 3),  # Q3: bottom-right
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

        # Save initial board state
        self.history.append(copy.deepcopy(self.board))

    def rotate_quadrant_clockwise(self, board, q):
        """סיבוב הרבע ״q״ ב-90 מעלות ימינה.

        מסובב את רבע q (אחד מהארבעה) בכיוונים עד השנויים במקומו במטופל.

        איברים:
            board: רשימת דו-מימדית שמייצגת את לוח המשחק
            q: מספר שלם 0-3 המייצג את הרבע לסיבוב (0=שמאל-עליון, 1=ימין-עליון, 2=שמאל-תחתון, 3=ימין-תחתון)

        החזרות:
            לא מחזיר
        """
        r0, c0 = self.QUADRANTS[q]
        # Extract the 3x3 quadrant using slices
        quadrant = [row[c0:c0 + self.QUADRANT] for row in board[r0:r0 + self.QUADRANT]]
        # Rotate 90 degrees clockwise: transpose and reverse each row
        rotated = [list(row) for row in zip(*quadrant[::-1])]
        # Write back using slice assignment
        for r in range(self.QUADRANT):
            board[r0 + r][c0:c0 + self.QUADRANT] = rotated[r]

    def rotate_quadrant_counter_clockwise(self, board, q):
        """סיבוב הרבע ״q״ ב-90 מעלות שמאלה.

        מסיבב את הרבע q (אחד מהארבעה) בכיוונים עד השנויים במקומו במטופל.

        איברים:
            board: רשימת שני ממדות שמייצגת את לוח המשחק
            q: מספר שלם 0-3 המייצג את הרבע לסיבוב (0=שמאל-עליון, 1=ימינ-עליון, 2=שמאל-תחתון, 3=ימינ-תחתון)

        החזרות:
            לא מחזיר
        """
        r0, c0 = self.QUADRANTS[q]
        # Extract the 3x3 quadrant using slices
        quadrant = [row[c0:c0 + self.QUADRANT] for row in board[r0:r0 + self.QUADRANT]]
        # Rotate 90 degrees counter-clockwise: transpose and reverse result
        rotated = [list(row) for row in zip(*quadrant)][::-1]
        # Write back using slice assignment
        for r in range(self.QUADRANT):
            board[r0 + r][c0:c0 + self.QUADRANT] = rotated[r]

    def check_win_at_position(self, board, row, col, player):
        """בודק אם player ניצח דרך המיקום (row, col).

        בודק בלבד את השורה, העמודה והדיאגנואלים שחורבים בתא זה - יעילות O(WIN).

        איברים:
            board: רשימת שני ממדות שמייצגת את לוח המשחק
            row: מספר שלם - השורה שבה לבדוק
            col: מספר שלם - העמודה שבה לבדוק
            player: 1 (X) או -1 (O) - השחקן לבדיקה

        החזרות:
            bool: True אם יש חמש כדורים ברצף בשורה, עמודה או דיאגנואל שמכיל את (row, col)
        """
        # Check row: look for 5 consecutive in same row containing col
        row_start = max(0, col - self.WIN + 1)
        row_end = min(col + 1, self.SIZE - self.WIN + 1)
        for c in range(row_start, row_end):
            if all(board[row][c + i] == player for i in range(self.WIN)):
                return True
        # Check column: look for 5 consecutive in same column containing row
        col_start = max(0, row - self.WIN + 1)
        col_end = min(row + 1, self.SIZE - self.WIN + 1)
        for r in range(col_start, col_end):
            if all(board[r + i][col] == player for i in range(self.WIN)):
                return True
        # Check diagonal (top-left to bottom-right): look for 5 consecutive
        diag1_start = max(0, row - col, row - self.WIN + 1)
        diag1_start = max(diag1_start, 0)
        diag1_end = min(self.SIZE - self.WIN + 1, row - col + 1)
        for r in range(diag1_start, diag1_end):
            c_start = r - row + col
            if c_start >= 0 and c_start + self.WIN <= self.SIZE:
                if all(board[r + i][c_start + i] == player for i in range(self.WIN)):
                    return True
        # Check anti-diagonal (top-right to bottom-left)
        diag2_start = max(0, row - (self.SIZE - 1 - col))
        diag2_end = min(self.SIZE - self.WIN + 1, row + 1)
        for r in range(diag2_start, diag2_end):
            c_start = col + row - r
            if c_start >= self.WIN - 1:
                if all(board[r + i][c_start - i] == player for i in range(self.WIN)):
                    return True
        return False

    def check_win(self, board, player):
        """בודק אם player ניצח באזורי המשחק.

        מבדקת את כל השורות, העמודות והדיאגנואלים של הלוח כולו - יעילות O(SIZE²).

        איברים:
            board: רשימת שני ממדות שמייצגת את לוח המשחק
            player: 1 (X) או -1 (O) - השחקן לבדיקה

        החזרות:
            bool: True אם player יש לו חמש כדורים ברצף בשורה, עמודה או דיאגנואל
        """
        for r in range(self.SIZE):
            for c in range(self.SIZE - self.WIN + 1):
                if all(board[r][c + i] == player for i in range(self.WIN)):
                    return True
        for c in range(self.SIZE):
            for r in range(self.SIZE - self.WIN + 1):
                if all(board[r + i][c] == player for i in range(self.WIN)):
                    return True
        for r in range(self.SIZE - self.WIN + 1):
            for c in range(self.SIZE - self.WIN + 1):
                if all(board[r + i][c + i] == player for i in range(self.WIN)):
                    return True
                if all(board[r + i][c + self.WIN - 1 - i] == player
                       for i in range(self.WIN)):
                    return True
        return False

    def get_winning_move(self, player):
        """מוצא מהלך מנצח לשחקן, אם קיים."""
        for r, c in self.available:
            self.board[r][c] = player
            # After placement, we need to check if any rotation creates a win
            for q in range(4):
                # Check CW
                temp_board = copy.deepcopy(self.board)
                self.rotate_quadrant_clockwise(temp_board, q)
                if self.check_win(temp_board, player):
                    self.board[r][c] = self.EMPTY
                    return (r, c, q, 'cw')
                # Check CCW
                temp_board = copy.deepcopy(self.board)
                self.rotate_quadrant_counter_clockwise(temp_board, q)
                if self.check_win(temp_board, player):
                    self.board[r][c] = self.EMPTY
                    return (r, c, q, 'ccw')
            self.board[r][c] = self.EMPTY
        return None

    def get_blocking_move(self, player):
        """מוצא מהלך לחסימת ניצחון של היריב, אם קיים."""
        opponent = -player
        return self.get_winning_move(opponent)

    def grade_history(self):
        """מדרג את היסטוריית המשחק לפי התוצאה הסופית."""
        if self.winner is None:
            grade = 0.1 # תיקו
        else:
            grade = 1 if self.winner == self.AGENT else -1

        for board_state in reversed(self.history):
            self.graded_history.append((copy.deepcopy(board_state), grade))
            grade *= 0.9  # גורם דעיכה (Gamma)


    def _apply_rotation_coords(self, row, col, q, direction):
        """מחשב מיקום חדש של תא לאחר סיבוב הרבע.

        מחשב את המיקום המתוקף של תא אחרי סיבוב אחד בהרבע ספציפי.

        איברים:
            row: מספר שלם - השורה של התא לסיבוב
            col: מספר שלם - העמודה של התא לסיבוב
            q: מספר שלם 0-3 - הרבע שנסחר
            direction: מחרוזת 'cw' או 'ccw' - כיוון הסיבוב

        החזרות:
            tuple[int, int]: (שורה, עמודה) החדשים של התא בלוח המשורשים
        """
        r0, c0 = self.QUADRANTS[q]
        if not (r0 <= row < r0 + self.QUADRANT and c0 <= col < c0 + self.QUADRANT):
            # Cell not in this quadrant, no change
            return (row, col)
        # Relative position within quadrant
        rel_r, rel_c = row - r0, col - c0
        if direction == 'cw':
            # Clockwise: (rel_r, rel_c) -> (rel_c, QUAD-1-rel_r)
            new_rel_r, new_rel_c = rel_c, self.QUADRANT - 1 - rel_r
        else:
            # Counter-clockwise: (rel_r, rel_c) -> (QUAD-1-rel_c, rel_r)
            new_rel_r, new_rel_c = self.QUADRANT - 1 - rel_c, rel_r
        return (r0 + new_rel_r, c0 + new_rel_c)

    def reset(self):
        """איפוס המשחק למצב בסיסי.

        מחזיר את הלוח, הרשימות והמשתנים למצבו ההתחלתי.

        איברים:
            (לא קיים)

        החזרות:
            (לא קיים) - לא מחזיר ערך
        """
        self.board = [[self.EMPTY for _ in range(self.SIZE)] for _ in range(self.SIZE)]
        self.available = [(r, c) for r in range(self.SIZE) for c in range(self.SIZE)]
        self.winner = None
        self.finished = False
        self.turn = self.AGENT
        self.history = [copy.deepcopy(self.board)]
        self.graded_history = []
        self.move_history = []

    def random_move(self, player):
        """בוצע תנועה א aleatorית לשחקן.

        בוחר תא ריק אקראית, מניח בו כדור, ומסתיר אחד מהרבעים באקראי.
        שומר את מצב הלוח אחרי כל שלב (הנחה + סיבוב) ב-self.history.

        איברים:
            player: 1 (X) או -1 (O) - השחקן הבוצע את התנועה

        החזרות:
            bool: True אם התנועה הושלמה, False אם המשימה נגמרה או אין תאים פנויים
        """
        if self.finished:
            return False
        if not self.available:
            return False

        # 1. Place a marble on a random empty cell.
        placed_row, placed_col = random.choice(self.available)
        self.board[placed_row][placed_col] = player
        self.available.remove((placed_row, placed_col))

        # Save board state after placing marble
        self.history.append(copy.deepcopy(self.board))

        # Record the move in history (for move tracking)
        move_record = {
            'placed_pos': (placed_row, placed_col),
            'player': player
        }

        # 2. Rotate a random quadrant in a random direction.
        q = random.randint(0, 3)
        direction = 'cw' if random.random() < 0.5 else 'ccw'

        if direction == 'cw':
            self.rotate_quadrant_clockwise(self.board, q)
            move_record['direction'] = 'cw'
        else:
            self.rotate_quadrant_counter_clockwise(self.board, q)
            move_record['direction'] = 'ccw'

        move_record['quadrant'] = q

        # Find where our marble ended up after rotation (if it was in the rotated quadrant)
        end_pos = self._apply_rotation_coords(placed_row, placed_col, q, direction)

        move_record['end_pos'] = end_pos

        # Save move record separately from board states
        if not hasattr(self, 'move_history'):
            self.move_history = []
        self.move_history.append(move_record)

        # Save board state after rotation
        self.history.append(copy.deepcopy(self.board))

        # Check for a win - only check lines through the marble's final position
        if self.check_win_at_position(self.board, end_pos[0], end_pos[1], player):
            self.winner = player
            self.finished = True
        elif not self.available:
            self.winner = None  # draw
            self.finished = True

        if self.finished:
            self.grade_history()

        # Switch turns.
        self.turn = -player
        return True

    def play(self):
        """משחק מלא עם שני הצדדים בוחרים תנועות אקראיות .

        ממלא עד שהמשחק מסתיים.

        איברים:
            (לא קיים)

        החזרות:
            int או None: 1 (X) אם הסוכן ניצח, -1 (O) אם השחקן ניצח
        """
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
