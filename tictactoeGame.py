import copy
import random

# ייצוג בלוח
# 1  -> Agent
# -1  -> Player


class Game:
    """
    מייצגת ומנהלת משחק בודד של איקס-עיגול על לוח בגודל 4x4.
    שני שחקנים: Agent (1) ו-Player (-1).
    מטרת המשחק: רצף של ארבעה סימנים זהים בשורה, בעמודה או באלכסון.
    המהלך הראשון של הסוכן נבחר באקראי מבין התאים האלכסוניים הפנויים.
    הסוכן נותן עדיפות לניצחון ולחסימה מיידיים, ומשלב חקירה, מזלגות ומילון.
    אחרי עשרה מהלכים, minimax משמש כשלב גיבוי בכל תור
    שבו השלבים הקודמים לא בחרו מהלך.
    היריב מחפש ניצחון או חסימה מיידיים, ואחרת בוחר באקראי.
    ה-Agent הוא זה שפותח את המשחק.
    """

    def __init__(self, history_dict=None, exploration_rate=0.25,
                 dictionary_coverage=0.60, random_opponent=False):
        if not 0 <= exploration_rate <= 1:
            raise ValueError("exploration_rate must be between 0 and 1")
        if not 0 <= dictionary_coverage <= 1:
            raise ValueError("dictionary_coverage must be between 0 and 1")

        self.board = [[0, 0, 0, 0] for _ in range(4)]
        self.available_places = [(row, col) for row in range(4) for col in range(4)]
        self.history = []
        self.history.append(copy.deepcopy(self.board))
        self.history_with_grade = []
        self.winner = None
        self.finished = False
        self.gama = 0.9
        self.strGradedHistory = []
        self.history_dict = history_dict or {}
        self.exploration_rate = exploration_rate
        self.dictionary_coverage = dictionary_coverage
        self.random_opponent = random_opponent
        self.agent_moves_played = 0

    def _make_move(self, row, col, player):
        self.board[row][col] = player
        self.available_places.remove((row, col))
        self.history.append(copy.deepcopy(self.board))
        if player == 1:
            self.agent_moves_played += 1
        if self.check_win(player):
            self.winner = player
            self.finished = True
        elif not self.available_places:
            self.winner = 0
            self.finished = True

    def agent_move(self):
        if self.finished:
            return False

        if self.agent_moves_played == 0:
            diagonal_places = [
                (0, 0), (1, 1), (2, 2), (3, 3),
                (0, 3), (1, 2), (2, 1), (3, 0),
            ]
            available_diagonals = [place for place in diagonal_places
                                   if place in self.available_places]
            if available_diagonals:
                row, col = random.choice(available_diagonals)
                self._make_move(row, col, 1)
                return True
        if self.find_winning_move(1):
            return True
        if self.block_opponent(1):
            return True
        if random.random() < self.exploration_rate:
            row, col = random.choice(self.available_places)
            self._make_move(row, col, 1)
            return True
        if self.block_opponent_fork(1):
            return True
        if self.find_forking_move(1):
            return True
        if self.choose_dictionary_move(1):
            return True
        if len(self.history) - 1 >= 10 and self.choose_minimax_move(1):
            return True

        row, col = random.choice(self.available_places)
        self._make_move(row, col, 1)
        return True

    def choose_dictionary_move(self, player):
        """Use saved grades when enough possible next boards are known."""
        scored_moves = []
        for row, col in self.available_places:
            next_board = copy.deepcopy(self.board)
            next_board[row][col] = player
            board_string = self.rotated_board_string(next_board)
            saved_result = self.history_dict.get(board_string)
            if saved_result is None:
                board_key = self.board_string_to_key(board_string)
                saved_result = self.history_dict.get(board_key)
            if saved_result is not None:
                scored_moves.append((saved_result[0], row, col))

        if not self.available_places:
            return False
        if len(scored_moves) / len(self.available_places) < self.dictionary_coverage:
            return False

        if player == 1:
            best_grade = max(move[0] for move in scored_moves)
        else:
            best_grade = min(move[0] for move in scored_moves)

        best_moves = [(row, col) for grade, row, col in scored_moves
                      if grade == best_grade]
        row, col = random.choice(best_moves)
        self._make_move(row, col, player)
        return True

    def choose_minimax_move(self, player=1):
        """Search every continuation to a win or draw and play the best move."""
        if not self.available_places:
            return False

        board = copy.deepcopy(self.board)
        best_score = float("-inf") if player == 1 else float("inf")
        best_moves = []

        for row, col in self.available_places:
            board[row][col] = player
            remaining_places = [place for place in self.available_places
                                if place != (row, col)]
            score = self._minimax_score(
                board, remaining_places, -player,
                float("-inf"), float("inf"), 1
            )
            board[row][col] = 0

            if ((player == 1 and score > best_score)
                    or (player == -1 and score < best_score)):
                best_score = score
                best_moves = [(row, col)]
            elif score == best_score:
                best_moves.append((row, col))

        if not best_moves:
            return False

        row, col = random.choice(best_moves)
        self._make_move(row, col, player)
        return True

    def _minimax_score(self, board, available_places, player,
                       alpha, beta, ply):
        """Return an agent-centered score for a minimax search position."""
        if self.check_win(1, board):
            return 100000 - ply
        if self.check_win(-1, board):
            return -100000 + ply
        if not available_places:
            return 0

        if player == 1:
            value = float("-inf")
            for row, col in available_places:
                board[row][col] = player
                next_places = [place for place in available_places
                               if place != (row, col)]
                value = max(value, self._minimax_score(
                    board, next_places, -player, alpha, beta, ply + 1
                ))
                board[row][col] = 0
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return value

        value = float("inf")
        for row, col in available_places:
            board[row][col] = player
            next_places = [place for place in available_places
                           if place != (row, col)]
            value = min(value, self._minimax_score(
                board, next_places, -player, alpha, beta, ply + 1
            ))
            board[row][col] = 0
            beta = min(beta, value)
            if alpha >= beta:
                break
        return value

    def player_move(self):
        if self.finished:
            return False

        if not self.random_opponent:
            if self.find_winning_move(-1):
                return True
            if self.block_opponent(-1):
                return True

        row, col = random.choice(self.available_places)
        self._make_move(row, col, -1)
        return True

    def check_win(self, player, board = None):
        if board is None:
            board = self.board

        # שורות
        for row in board:
            if all(cell == player for cell in row):
                return True

        # עמודות
        for col in range(4):
            if all(board[row][col] == player for row in range(4)):
                return True

        # אלכסון ראשי
        if all(board[i][i] == player for i in range(4)):
            return True

        # אלכסון משני
        if all(board[i][3 - i] == player for i in range(4)):
            return True

        return False

    def grade_history(self):

        move_count = len(self.history) - 1
        gamma = self.gamma_for_move_count(move_count)

        if self.winner == 1:
            grade = 1
        if self.winner == -1:
            grade = -1
        if self.winner == 0:
            grade = 0.1

        for state in reversed(self.history):
            self.history_with_grade.append((state, grade))
            grade *= gamma

    @staticmethod
    def gamma_for_move_count(move_count):
        """Return new gamma for a completed game of the given length."""
        return 0.9 + (0.1 * (15 - move_count)) / 20

    def find_winning_move(self, player):
        for row, col in self.available_places:
            test_board = copy.deepcopy(self.board)
            test_board[row][col] = player
            if self.check_win(player, test_board):
                self._make_move(row, col, player)
                return True
        return False

    def find_forking_move(self, player):
        """Play a move that creates at least two distinct winning replies."""
        for row, col in self._forking_moves(player):
            self._make_move(row, col, player)
            return True
        return False

    def _forking_moves(self, player):
        """List moves that leave at least two distinct immediate wins."""
        forking_moves = []
        for row, col in self.available_places:
            test_board = copy.deepcopy(self.board)
            test_board[row][col] = player

            winning_replies = set()
            for next_row, next_col in self.available_places:
                if (next_row, next_col) == (row, col):
                    continue
                reply_board = copy.deepcopy(test_board)
                reply_board[next_row][next_col] = player
                if self.check_win(player, reply_board):
                    winning_replies.add((next_row, next_col))
                    if len(winning_replies) >= 2:
                        forking_moves.append((row, col))
                        break
        return forking_moves

    def block_opponent_fork(self, player):
        """Occupy a square where the opponent could create a fork."""
        opponent = -player
        if not self._forking_moves(opponent):
            return False

        best_move = None
        fewest_remaining_threats = None
        for row, col in self.available_places:
            test_board = copy.deepcopy(self.board)
            test_board[row][col] = player
            remaining_places = [place for place in self.available_places
                                if place != (row, col)]
            remaining_threats = self._forking_moves_on_board(
                opponent, test_board, remaining_places
            )
            if (fewest_remaining_threats is None
                    or len(remaining_threats) < fewest_remaining_threats):
                best_move = (row, col)
                fewest_remaining_threats = len(remaining_threats)
            if not remaining_threats:
                break

        self._make_move(best_move[0], best_move[1], player)
        return True

    def _forking_moves_on_board(self, player, board, available_places):
        """Find fork moves for a simulated board position."""
        forking_moves = []
        for row, col in available_places:
            test_board = copy.deepcopy(board)
            test_board[row][col] = player
            winning_replies = set()
            for next_row, next_col in available_places:
                if (next_row, next_col) == (row, col):
                    continue
                reply_board = copy.deepcopy(test_board)
                reply_board[next_row][next_col] = player
                if self.check_win(player, reply_board):
                    winning_replies.add((next_row, next_col))
                    if len(winning_replies) >= 2:
                        forking_moves.append((row, col))
                        break
        return forking_moves

    # להוסיף שתי פעולות המרה, לוח דו מימדי למחרוזת, ולהפך.
    # 1 - סוכן | 2 - שחקן
    def board_to_string(self, board):
        result = ""
        for row in board:
            for cell in row:
                if cell == -1:
                    result += "2"
                else:
                    result += str(cell)
        return result

    @staticmethod
    def board_string_to_key(board_string):
        """Interpret the 16 board digits as base 3 and return a decimal key."""
        if (not isinstance(board_string, str) or len(board_string) != 16
                or any(char not in "012" for char in board_string)):
            raise ValueError("A board must contain exactly 16 digits from 0, 1, 2")
        return str(int(board_string, 3))

    @staticmethod
    def key_to_board_string(key):
        """Convert a decimal JSON key back to 16 base-3 board digits."""
        if (not isinstance(key, str) or not key
                or any(char not in "0123456789" for char in key)):
            raise ValueError("A saved key must be a decimal string")
        number = int(key)
        if not 0 <= number < 3 ** 16 or str(number) != key:
            raise ValueError("Invalid saved board key")
        digits = ""
        while number > 0:
            number, remainder = divmod(number, 3)
            digits = str(remainder) + digits
        return digits.zfill(16)

    def string_to_board(self, board_string):
        board = []
        for i in range(0, 16, 4):
            row = []
            for char in board_string[i:i + 4]:
                if char == "2":
                    row.append(-1)
                else:
                    row.append(int(char))
            board.append(row)
        return board


    def block_opponent(self, player):
        for row, col in self.available_places:
            test_board = copy.deepcopy(self.board)
            test_board[row][col] = -1*player
            if self.check_win(-1*player, test_board):
                self._make_move(row, col, player)
                return True
        return False

    def rotate_board(self, board):
        size = len(board)
        rotated = []

        for col in range(size):
            row = []
            for r in range(size - 1, -1, -1):
                row.append(board[r][col])
            rotated.append(row)

        return rotated

    def rotated_board_string(self, board):
        rotations = []
        current = board

        for _ in range(4):
            rotations.append(self.board_to_string(current))
            current = self.rotate_board(current)

        return min(rotations)

    def graded_history_to_string(self):
        self.strGradedHistory = []

        for state, grade in self.history_with_grade:
            key = self.rotated_board_string(state)
            self.strGradedHistory.append((key, grade))

    def reset(self):
        """Reset the game to its initial state."""
        self.board = [[0, 0, 0, 0] for _ in range(4)]
        self.available_places = [
            (row, col) for row in range(4) for col in range(4)
        ]

        self.history = [copy.deepcopy(self.board)]
        self.history_with_grade = []
        self.strGradedHistory = []

        self.winner = None
        self.finished = False
        self.agent_moves_played = 0

    def play(self):
        while not self.finished:
            self.agent_move()
            if self.finished:
                break
            self.player_move()

        self.grade_history()
        self.graded_history_to_string()
        return self.winner
