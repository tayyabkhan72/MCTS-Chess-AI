"""Backpropagation phase of MCTS."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .node import MCTSNode


def backpropagate(node: 'MCTSNode', result: float):
    """Backpropagate simulation result up the tree.
    
    Updates win/visit statistics for all nodes on path from
    leaf to root.
    
    Args:
        node: Leaf node where simulation started
        result: Simulation result (1.0=win, 0.5=draw, 0.0=loss)
               from perspective of player at leaf node
    """
    node.backpropagate(result)
