"""Selection phase of MCTS."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .node import MCTSNode


def select_node(node: 'MCTSNode', exploration_constant: float = 1.41) -> 'MCTSNode':
    """Select a leaf node using UCB1.
    
    Traverse the tree from root to leaf, selecting children with
    highest UCB1 score at each level.
    
    Args:
        node: Starting node (typically root)
        exploration_constant: UCB1 exploration parameter
        
    Returns:
        Selected leaf node
    """
    current = node
    
    # Traverse down the tree while node is fully expanded
    while current.is_fully_expanded and not current.is_terminal():
        if not current.children:
            break
        current = current.select_best_child(exploration_constant)
    
    return current
