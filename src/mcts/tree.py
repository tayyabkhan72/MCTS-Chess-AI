"""MCTS Tree structure."""

from typing import Optional
from .node import MCTSNode
from ..chess.board import Board


class MCTSTree:
    """Manages the Monte Carlo search tree."""
    
    def __init__(self, board: Board):
        """Initialize MCTS tree.
        
        Args:
            board: Initial board position
        """
        self.root = MCTSNode(board)
    
    def reset(self, board: Board):
        """Reset the tree with a new root position.
        
        Args:
            board: New board position
        """
        self.root = MCTSNode(board)
    
    def advance_to_move(self, move) -> bool:
        """Advance the tree to a child node matching the move.
        
        This allows reusing the search tree after a move is made.
        
        Args:
            move: Move that was made
            
        Returns:
            True if child was found and tree was advanced
        """
        for child in self.root.children:
            if child.move == move:
                # Found the child, make it the new root
                child.parent = None
                self.root = child
                return True
        
        # Move not found in tree, need to create new root
        new_board = self.root.board.copy()
        new_board.make_move(move)
        self.root = MCTSNode(new_board)
        return False
    
    def get_statistics(self) -> dict:
        """Get statistics about the tree.
        
        Returns:
            Dictionary with tree statistics
        """
        total_nodes = self._count_nodes(self.root)
        max_depth = self._get_max_depth(self.root)
        
        return {
            'root_visits': self.root.visits,
            'root_win_rate': self.root.win_rate,
            'total_nodes': total_nodes,
            'max_depth': max_depth,
            'num_children': len(self.root.children)
        }
    
    def _count_nodes(self, node: MCTSNode) -> int:
        """Recursively count nodes in tree.
        
        Args:
            node: Current node
            
        Returns:
            Total number of nodes in subtree
        """
        count = 1
        for child in node.children:
            count += self._count_nodes(child)
        return count
    
    def _get_max_depth(self, node: MCTSNode, current_depth: int = 0) -> int:
        """Get maximum depth of tree.
        
        Args:
            node: Current node
            current_depth: Current depth level
            
        Returns:
            Maximum depth
        """
        if not node.children:
            return current_depth
        
        return max(self._get_max_depth(child, current_depth + 1) 
                  for child in node.children)
    
    def get_principal_variation(self, max_depth: int = 10) -> list:
        """Get the principal variation (most visited path).
        
        Args:
            max_depth: Maximum depth to traverse
            
        Returns:
            List of moves in principal variation
        """
        pv = []
        node = self.root
        depth = 0
        
        while node.children and depth < max_depth:
            best_child = node.select_most_visited_child()
            if best_child and best_child.move:
                pv.append(best_child.move)
                node = best_child
                depth += 1
            else:
                break
        
        return pv
