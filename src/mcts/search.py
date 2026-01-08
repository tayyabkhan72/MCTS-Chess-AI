"""Main MCTS search algorithm."""

import time
from typing import Optional
from .node import MCTSNode
from .tree import MCTSTree
from .selection import select_node
from .expansion import expand_node
from .simulation import simulate
from .backpropagation import backpropagate
from ..chess.board import Board
from ..chess.moves import Move


class MCTSSearch:
    """Monte Carlo Tree Search engine."""
    
    def __init__(self, exploration_constant: float = 1.41):
        """Initialize MCTS search.
        
        Args:
            exploration_constant: UCB1 exploration parameter (typically sqrt(2))
        """
        self.exploration_constant = exploration_constant
        self.tree: Optional[MCTSTree] = None
    
    def search(self, board: Board, time_limit: float = 1.0, 
               iteration_limit: Optional[int] = None) -> Optional[Move]:
        """Perform MCTS to find the best move.
        
        Args:
            board: Current board position
            time_limit: Time limit in seconds
            iteration_limit: Maximum number of iterations (None for time-based)
            
        Returns:
            Best move found or None
        """
        # Initialize or reset tree
        if self.tree is None:
            self.tree = MCTSTree(board)
        else:
            self.tree.reset(board)
        
        start_time = time.time()
        iterations = 0
        
        # Main MCTS loop
        while True:
            # Check termination conditions
            elapsed = time.time() - start_time
            if elapsed >= time_limit:
                break
            if iteration_limit and iterations >= iteration_limit:
                break
            
            # Single MCTS iteration
            self._do_iteration()
            iterations += 1
        
        # Select best move
        best_child = self.tree.root.select_most_visited_child()
        
        # Print search statistics
        stats = self.tree.get_statistics()
        print(f"\nMCTS Search completed:")
        print(f"  Iterations: {iterations}")
        print(f"  Time: {elapsed:.2f}s")
        print(f"  Nodes: {stats['total_nodes']}")
        print(f"  Root visits: {stats['root_visits']}")
        print(f"  Root win rate: {stats['root_win_rate']:.3f}")
        
        if best_child:
            print(f"  Best move: {best_child.move} (visits: {best_child.visits}, "
                  f"win rate: {best_child.win_rate:.3f})")
            
            # Show principal variation
            pv = self.tree.get_principal_variation(5)
            if pv:
                pv_str = " ".join(str(m) for m in pv)
                print(f"  Principal variation: {pv_str}")
            
            return best_child.move
        
        return None
    
    def _do_iteration(self):
        """Perform one iteration of MCTS (selection, expansion, simulation, backpropagation)."""
        # 1. Selection - traverse tree to find leaf node
        leaf = select_node(self.tree.root, self.exploration_constant)
        
        # 2. Expansion - add new child if not terminal
        if not leaf.is_terminal():
            leaf = expand_node(leaf)
        
        # 3. Simulation - play out random game from leaf
        result = simulate(leaf.board)
        
        # 4. Backpropagation - update statistics
        backpropagate(leaf, result)
    
    def advance_to_move(self, move: Move) -> bool:
        """Advance the search tree to reflect a move being made.
        
        This allows reusing previous search results.
        
        Args:
            move: Move that was made
            
        Returns:
            True if tree was successfully advanced
        """
        if self.tree:
            return self.tree.advance_to_move(move)
        return False
    
    def get_statistics(self) -> dict:
        """Get current search statistics.
        
        Returns:
            Dictionary with statistics
        """
        if self.tree:
            return self.tree.get_statistics()
        return {}
