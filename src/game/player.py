"""Player interface and implementations."""

from abc import ABC, abstractmethod
from typing import Optional
from ..chess.board import Board
from ..chess.moves import Move, MoveGenerator


class Player(ABC):
    """Abstract base class for chess players."""
    
    @abstractmethod
    def get_move(self, board: Board) -> Optional[Move]:
        """Get the player's move for the current position.
        
        Args:
            board: Current board state
            
        Returns:
            Move to make or None
        """
        pass


class HumanPlayer(Player):
    """Human player that inputs moves via console."""
    
    def get_move(self, board: Board) -> Optional[Move]:
        """Get move from human input.
        
        Args:
            board: Current board state
            
        Returns:
            Move to make or None
        """
        move_gen = MoveGenerator(board)
        legal_moves = move_gen.generate_legal_moves(board.current_player)
        
        if not legal_moves:
            return None
        
        while True:
            try:
                # Show available moves
                print(f"\nLegal moves ({len(legal_moves)}): ", end="")
                move_strs = [str(m) for m in legal_moves[:10]]
                if len(legal_moves) > 10:
                    move_strs.append(f"... and {len(legal_moves) - 10} more")
                print(", ".join(move_strs))
                
                # Get input
                move_input = input("Enter move (e.g., e2e4) or 'help' for all moves: ").strip().lower()
                
                if move_input == 'help':
                    print("\nAll legal moves:")
                    for i, move in enumerate(legal_moves):
                        print(f"{i+1}. {move}", end="  ")
                        if (i + 1) % 6 == 0:
                            print()
                    print()
                    continue
                
                if move_input == 'quit':
                    return None
                
                # Try to parse move
                move = Move.from_algebraic(move_input)
                
                # Check if move is legal
                if move in legal_moves:
                    return move
                else:
                    print("Illegal move! Try again.")
                    
            except Exception as e:
                print(f"Invalid input: {e}. Try again (format: e2e4)")


class AIPlayer(Player):
    """AI player using Monte Carlo Tree Search."""
    
    def __init__(self, search_time: float = 2.0, exploration_constant: float = 1.41):
        """Initialize AI player.
        
        Args:
            search_time: Time limit for MCTS search in seconds
            exploration_constant: UCB1 exploration parameter
        """
        from ..mcts.search import MCTSSearch
        
        self.search_time = search_time
        self.mcts = MCTSSearch(exploration_constant)
    
    def get_move(self, board: Board) -> Optional[Move]:
        """Get move from MCTS search.
        
        Args:
            board: Current board state
            
        Returns:
            Best move found by MCTS
        """
        print(f"\nAI thinking (time limit: {self.search_time}s)...")
        move = self.mcts.search(board, time_limit=self.search_time)
        
        if move:
            # Advance tree to maintain search results
            self.mcts.advance_to_move(move)
        
        return move
