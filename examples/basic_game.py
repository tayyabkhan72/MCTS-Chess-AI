"""Basic game example - Human vs AI."""

from src.game.manager import GameManager
from src.game.player import HumanPlayer, AIPlayer


def main():
    """Run a simple human vs AI game."""
    print("Monte Carlo Chess - Basic Example")
    print("=" * 50)
    print()
    
    # Create players
    white_player = HumanPlayer()
    black_player = AIPlayer(search_time=2.0)
    
    # Create and run game
    game = GameManager(white_player, black_player)
    result = game.play_game(verbose=True)
    
    print(f"\nFinal result: {result.value}")


if __name__ == "__main__":
    main()
