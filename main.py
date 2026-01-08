"""Monte Carlo Chess - Main entry point."""

import sys
import argparse
from src.game.manager import GameManager
from src.game.player import HumanPlayer, AIPlayer
from src.utils.config import Config


def main():
    """Main entry point for Monte Carlo Chess."""
    parser = argparse.ArgumentParser(description="Monte Carlo Chess - Chess with MCTS AI")
    
    parser.add_argument('--mode', type=str, default='human-vs-ai',
                       choices=['human-vs-ai', 'ai-vs-ai', 'human-vs-human'],
                       help='Game mode')
    
    parser.add_argument('--ai-time', type=float, default=2.0,
                       help='AI thinking time in seconds (default: 2.0)')
    
    parser.add_argument('--difficulty', type=str, default='normal',
                       choices=['fast', 'normal', 'strong'],
                       help='AI difficulty level')
    
    parser.add_argument('--white-ai', action='store_true',
                       help='Make white an AI player (in human-vs-ai mode)')
    
    args = parser.parse_args()
    
    # Get configuration based on difficulty
    if args.difficulty == 'fast':
        config = Config.fast()
    elif args.difficulty == 'strong':
        config = Config.strong()
    else:
        config = Config.default()
    
    # Override with command line argument
    if args.ai_time:
        config.mcts_time_limit = args.ai_time
    
    print("=" * 60)
    print("MONTE CARLO CHESS")
    print("=" * 60)
    print(f"Mode: {args.mode}")
    print(f"AI Difficulty: {args.difficulty}")
    print(f"AI Thinking Time: {config.mcts_time_limit}s")
    print("=" * 60)
    print()
    
    # Set up players based on mode
    if args.mode == 'human-vs-ai':
        if args.white_ai:
            white_player = AIPlayer(config.mcts_time_limit, config.mcts_exploration_constant)
            black_player = HumanPlayer()
            print("You are playing as BLACK")
        else:
            white_player = HumanPlayer()
            black_player = AIPlayer(config.mcts_time_limit, config.mcts_exploration_constant)
            print("You are playing as WHITE")
    
    elif args.mode == 'ai-vs-ai':
        white_player = AIPlayer(config.mcts_time_limit, config.mcts_exploration_constant)
        black_player = AIPlayer(config.mcts_time_limit, config.mcts_exploration_constant)
        print("Watching AI vs AI game")
    
    else:  # human-vs-human
        white_player = HumanPlayer()
        black_player = HumanPlayer()
        print("Two player game")
    
    print("\nStarting game...")
    print("Enter moves in format: e2e4 (from square to square)")
    print("Type 'help' to see all legal moves, 'quit' to exit")
    print()
    
    # Create and play game
    game = GameManager(white_player, black_player)
    game.play_game(verbose=True)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nGame interrupted by user. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
