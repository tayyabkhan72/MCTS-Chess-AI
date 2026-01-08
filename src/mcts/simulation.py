"""Simulation (playout/rollout) phase of MCTS."""

import random
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..chess.board import Board


def simulate(board: 'Board', max_moves: int = 200) -> float:
    """Simulate a random game from the given position.
    
    Plays random moves until game ends or move limit reached.
    
    Args:
        board: Board position to simulate from
        max_moves: Maximum number of moves to simulate
        
    Returns:
        Result from perspective of player at start of simulation:
        1.0 for win, 0.5 for draw, 0.0 for loss
    """
    from ..chess.moves import MoveGenerator
    from ..chess.rules import get_game_state, GameState
    
    # Copy board to avoid modifying original
    sim_board = board.copy()
    starting_player = sim_board.current_player
    
    moves_made = 0
    
    # Play out random moves
    while moves_made < max_moves:
        # Check game state
        state = get_game_state(sim_board)
        
        if state == GameState.CHECKMATE:
            # Current player is checkmated, opponent wins
            winner = sim_board.current_player.opposite()
            return 1.0 if winner == starting_player else 0.0
        
        if state in [GameState.STALEMATE, GameState.DRAW_BY_FIFTY_MOVES,
                    GameState.DRAW_BY_INSUFFICIENT_MATERIAL, GameState.DRAW_BY_REPETITION]:
            return 0.5
        
        # Generate legal moves
        move_gen = MoveGenerator(sim_board)
        legal_moves = move_gen.generate_legal_moves(sim_board.current_player)
        
        if not legal_moves:
            # No legal moves - stalemate or checkmate
            from ..chess.rules import is_check
            if is_check(sim_board, sim_board.current_player):
                # Checkmate
                winner = sim_board.current_player.opposite()
                return 1.0 if winner == starting_player else 0.0
            else:
                # Stalemate
                return 0.5
        
        # Select random move (can be improved with heuristics)
        move = random.choice(legal_moves)
        sim_board.make_move(move)
        moves_made += 1
    
    # Move limit reached - evaluate position
    return _evaluate_position(sim_board, starting_player)


def _evaluate_position(board: 'Board', player) -> float:
    """Evaluate a position when simulation reaches move limit.
    
    Args:
        board: Board to evaluate
        player: Player to evaluate for
        
    Returns:
        Score between 0.0 and 1.0
    """
    from ..evaluation.heuristics import evaluate_material
    
    # Simple material evaluation
    score = evaluate_material(board)
    
    # Normalize to 0-1 range
    # Positive score favors white, negative favors black
    from ..chess.pieces import Color
    
    if player == Color.WHITE:
        eval_score = score
    else:
        eval_score = -score
    
    # Convert to probability-like score
    # Using tanh to map to (0, 1) range smoothly
    import math
    normalized = (math.tanh(eval_score / 1000.0) + 1.0) / 2.0
    
    return normalized
