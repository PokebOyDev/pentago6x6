from game import Game

class Games:
    def __init__(self):
           self.numGames = 1000

    def run_game(self):
        game = Game()
        wins = {game.AGENT: 0, game.PLAYER: 0, None: 0}
        for _ in range(self.numGames):
            result = game.play()
            wins[result] += 1
            game.reset()

        print(f"Agent wins: {wins[game.AGENT]}")
        print(f"Player wins: {wins[game.PLAYER]}")
        print(f"Draws:      {wins[None]}")


Games.run_game(Games())