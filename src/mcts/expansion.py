"""Expansion phase of MCTS."""

from typing import TYPE_CHECKING
import random

if TYPE_CHECKING:
    from .node import MCTSNode


def expand_node(node: 'MCTSNode') -> 'MCTSNode':
    """Expand a node by adding a new child.
    
    Select a random untried move and create a new child node.
    
    Args:
        node: Node to expand
        
    Returns:
        Newly created child node or the node itself if terminal
    """
    # If node is terminal, return it
    if node.is_terminal():
        return node
    
    # Get untried moves
    untried_moves = node.get_untried_moves()
    
    # If no untried moves, node is fully expanded
    if not untried_moves:
        node.is_fully_expanded = True
        return node
    
    # Select random untried move
    move = random.choice(untried_moves)
    
    # Create and return new child
    child = node.add_child(move)
    return child
