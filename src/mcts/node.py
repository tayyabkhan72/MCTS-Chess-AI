"""MCTS Node representation."""

import math
from typing import Optional, List, TYPE_CHECKING

if TYPE_CHECKING:
    from ..chess.board import Board
    from ..chess.moves import Move


class MCTSNode:
    """Represents a node in the Monte Carlo Tree Search."""
    
    def __init__(self, board: 'Board', move: Optional['Move'] = None, 
                 parent: Optional['MCTSNode'] = None):
        """Initialize MCTS node.
        
        Args:
            board: Chess board state at this node
            move: Move that led to this node
            parent: Parent node
        """
        self.board = board.copy()
        self.move = move
        self.parent = parent
        self.children: List['MCTSNode'] = []
        
        # MCTS statistics
        self.visits = 0
        self.wins = 0.0
        self.draws = 0.0
        
        # Node state
        self.is_fully_expanded = False
        self.untried_moves: Optional[List['Move']] = None
    
    @property
    def win_rate(self) -> float:
        """Calculate win rate for this node.
        
        Returns:
            Win rate (0.0 to 1.0)
        """
        if self.visits == 0:
            return 0.0
        # Wins count as 1, draws as 0.5
        return (self.wins + 0.5 * self.draws) / self.visits
    
    def ucb1_score(self, exploration_constant: float = 1.41) -> float:
        """Calculate UCB1 score for node selection.
        
        UCB1 formula: win_rate + C * sqrt(ln(parent_visits) / visits)
        
        Args:
            exploration_constant: Exploration parameter (typically sqrt(2))
            
        Returns:
            UCB1 score
        """
        if self.visits == 0:
            return float('inf')
        
        if self.parent is None or self.parent.visits == 0:
            return self.win_rate
        
        exploitation = self.win_rate
        exploration = exploration_constant * math.sqrt(
            math.log(self.parent.visits) / self.visits
        )
        
        return exploitation + exploration
    
    def select_best_child(self, exploration_constant: float = 1.41) -> 'MCTSNode':
        """Select child with highest UCB1 score.
        
        Args:
            exploration_constant: Exploration parameter
            
        Returns:
            Child node with best UCB1 score
        """
        if not self.children:
            raise ValueError("No children to select from")
        
        return max(self.children, key=lambda c: c.ucb1_score(exploration_constant))
    
    def select_most_visited_child(self) -> Optional['MCTSNode']:
        """Select child with most visits (for final move selection).
        
        Returns:
            Most visited child or None if no children
        """
        if not self.children:
            return None
        return max(self.children, key=lambda c: c.visits)
    
    def is_terminal(self) -> bool:
        """Check if this node represents a terminal game state.
        
        Returns:
            True if game is over
        """
        from ..chess.rules import get_game_state, GameState
        state = get_game_state(self.board)
        return state != GameState.PLAYING
    
    def get_untried_moves(self) -> List['Move']:
        """Get list of untried moves from this position.
        
        Returns:
            List of untried moves
        """
        if self.untried_moves is None:
            from ..chess.moves import MoveGenerator
            move_gen = MoveGenerator(self.board)
            self.untried_moves = move_gen.generate_legal_moves(self.board.current_player)
        
        return self.untried_moves
    
    def add_child(self, move: 'Move') -> 'MCTSNode':
        """Add a child node for a given move.
        
        Args:
            move: Move to make
            
        Returns:
            New child node
        """
        # Create new board state
        new_board = self.board.copy()
        new_board.make_move(move)
        
        # Create child node
        child = MCTSNode(new_board, move, self)
        self.children.append(child)
        
        # Remove from untried moves
        if self.untried_moves and move in self.untried_moves:
            self.untried_moves.remove(move)
        
        # Check if fully expanded
        if self.untried_moves is not None and len(self.untried_moves) == 0:
            self.is_fully_expanded = True
        
        return child
    
    def update(self, result: float):
        """Update node statistics after simulation.
        
        Args:
            result: Simulation result (1.0 for win, 0.5 for draw, 0.0 for loss)
                    from perspective of player who just moved
        """
        self.visits += 1
        
        # Result is from perspective of player who just moved
        # We need to flip it for the parent (whose turn it is at this node)
        if result == 1.0:
            self.wins += 1.0
        elif result == 0.5:
            self.draws += 1.0
        # Loss (0.0) doesn't add to wins or draws
    
    def backpropagate(self, result: float):
        """Propagate simulation result up the tree.
        
        Args:
            result: Simulation result from perspective of player at leaf node
        """
        node = self
        current_result = result
        
        while node is not None:
            node.update(current_result)
            # Flip result for parent (opponent's perspective)
            current_result = 1.0 - current_result if current_result in [0.0, 1.0] else 0.5
            node = node.parent
    
    def __repr__(self) -> str:
        """String representation of node."""
        move_str = str(self.move) if self.move else "root"
        return (f"MCTSNode(move={move_str}, visits={self.visits}, "
                f"wins={self.wins:.1f}, win_rate={self.win_rate:.3f})")
