from game import Game
import json
import math
from pathlib import Path
import tempfile

class Games:
    def __init__(self):
        self.agentWin = 0
        self.agentLose = 0
        self.tie = 0
        self.counter = 0
        self.historyDict = {}
        self.gameCount = 100000
        self.historyPath = Path(__file__).with_name("history.json")

    def save_dict(self, file_path):
        """Save the accumulated dictionary using compact decimal board keys."""
        data = {
            Game.board_string_to_key(board): values
            for board, values in self.historyDict.items()
        }
        path = Path(file_path)
        # Replace the old file only after the new JSON has been written.
        temporary_path = None
        try:
            with tempfile.NamedTemporaryFile(
                    mode="w", encoding="utf-8", dir=path.parent,
                    prefix=path.name + ".", suffix=".tmp", delete=False) as file:
                temporary_path = Path(file.name)
                json.dump(data, file, separators=(",", ":"), allow_nan=False)
            temporary_path.replace(path)
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

    def load_dict(self, file_path):
        """Load previous results; a missing or blank file means empty history."""
        try:
            with open(file_path, "r", encoding="utf-8-sig") as file:
                content = file.read()
        except FileNotFoundError:
            self.historyDict = {}
            return

        if not content.strip():
            self.historyDict = {}
            return

        try:
            data = json.loads(content)
        except json.JSONDecodeError as error:
            raise ValueError(
                f"Invalid JSON in {file_path} at line {error.lineno}, "
                f"column {error.colno}. The file has not been changed."
            ) from error

        if not isinstance(data, dict):
            raise ValueError("Saved history must be a JSON object")
        history = {}
        for key, values in data.items():
            board = Game.key_to_board_string(key)
            if not isinstance(values, list) or len(values) != 2:
                raise ValueError("Each board must have [average, count]")
            average, count = values
            if (type(average) not in (int, float)
                    or not math.isfinite(average) or not -1 <= average <= 1
                    or type(count) is not int or count <= 0):
                raise ValueError("Invalid board average or count")
            history[board] = (average, count)
        self.historyDict = history

    def add_game_to_dict(self, game):
        for board_string, grade in game.strGradedHistory:
            if board_string not in self.historyDict:
                self.historyDict[board_string] = (grade, 1)
            else:
                average, count = self.historyDict[board_string]
                new_average = (average * count + grade) / (count + 1)
                self.historyDict[board_string] = (new_average, count + 1)

    def run(self, file_path=None, save_results=True,
            dictionary_coverage=0.60, exploration_rate=0.10,
            random_opponent=True, grade_plot_path=None):
        path = Path(file_path) if file_path is not None else self.historyPath
        self.load_dict(path)
        self.agentWin = 0
        self.agentLose = 0
        self.tie = 0
        self.counter = 0
        progress_interval = max(1, min(5000, self.gameCount // 20))

        game = Game(
            self.historyDict,
            exploration_rate=exploration_rate,
            dictionary_coverage=dictionary_coverage,
            random_opponent=random_opponent,
        )

        for i in range(self.gameCount):
            game.reset()

            result = game.play()
            self.add_game_to_dict(game)
            self.counter += 1

            if result == 1:
                self.agentWin += 1
            elif result == -1:
                self.agentLose += 1
            else:
                self.tie += 1

            completed = i + 1
            if completed % progress_interval == 0 or completed == self.gameCount:
                print(
                    f"Progress: {completed:,}/{self.gameCount:,} "
                    f"({completed * 100 / self.gameCount:.1f}%) | "
                    f"wins: {self.agentWin:,}, losses: {self.agentLose:,}, "
                    f"draws: {self.tie:,}",
                    flush=True,
                )

        if save_results:
            self.save_dict(path)

        self.print_summary()
        if grade_plot_path is None:
            grade_plot_path = Path(__file__).with_name("grade_distribution.png")
        self.show_grades_histogram(grade_plot_path)

    def print_summary(self):
        print(f"Games: {self.counter:,}")
        if self.counter:
            print(f"Agent wins: {self.agentWin:,} ({self.agentWin * 100 / self.counter:.3f}%)")
            print(f"Agent losses: {self.agentLose:,} ({self.agentLose * 100 / self.counter:.3f}%)")
            print(f"Draws: {self.tie:,} ({self.tie * 100 / self.counter:.3f}%)")
        else:
            print(f"Agent wins: {self.agentWin:,}")
            print(f"Agent losses: {self.agentLose:,}")
            print(f"Draws: {self.tie:,}")

# checks
    def length_check(self):
        all_valid = True
        for board_string in self.historyDict:
            if len(board_string) != 16:
                print("Invalid board length:", board_string, "Length:", len(board_string))
                all_valid = False
        return all_valid

    def check_win(self):
        game = Game()
        all_valid = True
        for board_string, (grade, count) in self.historyDict.items():
            # The agent starts, so equal counts mean it is the agent's turn.
            if board_string.count("1") != board_string.count("2"):
                continue

            board = game.string_to_board(board_string)
            if game.check_win(1, board) or game.check_win(-1, board):
                continue

            lines = list(board)
            for col in range(4):
                lines.append([board[row][col] for row in range(4)])
            lines.append([board[i][i] for i in range(4)])
            lines.append([board[i][3 - i] for i in range(4)])

            for line in lines:
                if line.count(1) == 3 and line.count(0) == 1:
                    # The winning move adds one mark, so the completed-game
                    # length is the current board's marks plus one.
                    move_count = board_string.count("1") + board_string.count("2") + 1
                    expected_grade = game.gamma_for_move_count(move_count)
                    # Allow tiny rounding differences in the average grade.
                    if not abs(grade - expected_grade) <= 0.000000001:
                        print("Invalid winning-move grade:", board_string,
                              "Grade:", grade, "Expected:", expected_grade)
                        all_valid = False
                    break

        return all_valid

    def char_check(self):
        all_valid = True
        for board_string in self.historyDict:
            for char in board_string:
                if char not in "012":
                    print("Invalid board character:", repr(char), "Board:", repr(board_string))
                    all_valid = False
                    break
        return all_valid


    def count_check(self):
        all_valid = True
        for board_string in self.historyDict:
            agent_count = board_string.count("1")
            player_count = board_string.count("2")
            difference = agent_count - player_count
            if difference not in (-1, 0, 1):
                print("Invalid symbol counts:", board_string,
                      "Agent:", agent_count, "Player:", player_count,
                      "Difference:", difference)
                all_valid = False
        return all_valid

    def check_grades(self):
        all_valid = True
        for board_string, (grade, count) in self.historyDict.items():
            if not -1 <= grade <= 1:
                print("Invalid board grade:", board_string, "Grade:", grade)
                all_valid = False
        return all_valid

    def winner_grade_check(self):
        game = Game()
        all_valid = True
        for board_string, (grade, count) in self.historyDict.items():
            if grade == 1 or grade == -1:
                board = game.string_to_board(board_string)
                if not game.check_win(grade, board):
                    print("Grade does not match a win:", board_string,
                          "Grade:", grade)
                    all_valid = False
        return all_valid

    def tie_check(self):
        game = Game()
        all_valid = True
        for board_string, (grade, count) in self.historyDict.items():
            if "0" not in board_string:
                board = game.string_to_board(board_string)
                if not game.check_win(1, board) and not game.check_win(-1, board):
                    if abs(grade - 0.1) > 0.000000001:
                        print("Grade does not match a tie:", board_string,
                              "Grade:", grade)
                        all_valid = False
        return all_valid

    def check_board_number(self):
        all_valid = True
        for board_string, (grade, count) in self.historyDict.items():
            if type(count) is not int or count <= 0:
                print("Invalid board number:", repr(count),
                      "Board:", repr(board_string))
                all_valid = False
        return all_valid

    def show_grades_histogram(self, output_path=None):
        import matplotlib.pyplot as plt

        grades = []
        for grade, _ in self.historyDict.values():
            grades.append(grade)

        plt.figure()
        plt.hist(grades, bins=20, range=(-1, 1), edgecolor="black")
        plt.xlabel("Grade")
        plt.ylabel("Number of boards")
        plt.title("Board grade distribution")

        if output_path is None:
            plt.show()
        else:
            output_path = Path(output_path)
            plt.savefig(output_path, dpi=160, bbox_inches="tight")
            print(f"Grade distribution chart saved to: {output_path}")
        plt.close()
        return output_path

    def check_all(self):
        print("Length check:")
        self.length_check()
        print("Win check:")
        self.check_win()
        print("Chars check:")
        self.char_check()
        print("Count check:")
        self.count_check()
        print("Grade check:")
        self.check_grades()
        print("Win grade check:")
        self.winner_grade_check()
        print("Tie check:")
        self.tie_check()
        print("Board number check:")
        self.check_board_number()
        print("Board grade histogram:")
        self.show_grades_histogram()
if __name__ == "__main__":
    games = Games()
    # games.run()
    games.load_dict("history.json")
    print(len(games.historyDict))
