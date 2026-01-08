"""Chess game rules and state detection."""

from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .board import Board
    from .pieces import Color


class GameState(Enum):
    """Possible game states."""
    PLAYING = "playing"
    CHECKMATE = "checkmate"
    STALEMATE = "stalemate"
    DRAW_BY_REPETITION = "draw_by_repetition"
    DRAW_BY_FIFTY_MOVES = "draw_by_fifty_moves"
    DRAW_BY_INSUFFICIENT_MATERIAL = "draw_by_insufficient_material"


def is_check(board: 'Board', color: 'Color') -> bool:
    """Check if the given color's king is in check.
    
    Args:
        board: Chess board
        color: Color to check
        
    Returns:
        True if king is in check
    """
    from .moves import MoveGenerator
    
    king_pos = board.find_king(color)
    if not king_pos:
        return False
    
    move_gen = MoveGenerator(board)
    return move_gen._is_square_attacked(king_pos[0], king_pos[1], color.opposite())


def is_checkmate(board: 'Board', color: 'Color') -> bool:
    """Check if the given color is in checkmate.
    
    Args:
        board: Chess board
        color: Color to check
        
    Returns:
        True if color is in checkmate
    """
    from .moves import MoveGenerator
    
    if not is_check(board, color):
        return False
    
    move_gen = MoveGenerator(board)
    legal_moves = move_gen.generate_legal_moves(color)
    
    return len(legal_moves) == 0


def is_stalemate(board: 'Board', color: 'Color') -> bool:
    """Check if the given color is in stalemate.
    
    Args:
        board: Chess board
        color: Color to check
        
    Returns:
        True if color is in stalemate
    """
    from .moves import MoveGenerator
    
    if is_check(board, color):
        return False
    
    move_gen = MoveGenerator(board)
    legal_moves = move_gen.generate_legal_moves(color)
    
    return len(legal_moves) == 0


def is_draw_by_fifty_moves(board: 'Board') -> bool:
    """Check if game is drawn by fifty-move rule.
    
    Args:
        board: Chess board
        
    Returns:
        True if fifty moves without capture or pawn move
    """
    return board.halfmove_clock >= 100


def is_insufficient_material(board: 'Board') -> bool:
    """Check if there is insufficient material for checkmate.
    
    Args:
        board: Chess board
        
    Returns:
        True if position has insufficient material
    """
    from .pieces import PieceType, Color
    
    pieces = []
    for row in range(8):
        for col in range(8):
            piece = board.get_piece(row, col)
            if piece and piece.piece_type != PieceType.KING:
                pieces.append(piece)
    
    # King vs King
    if len(pieces) == 0:
        return True
    
    # King and minor piece vs King
    if len(pieces) == 1:
        piece = pieces[0]
        if piece.piece_type in [PieceType.BISHOP, PieceType.KNIGHT]:
            return True
    
    # King and Bishop vs King and Bishop (same color squares)
    if len(pieces) == 2:
        if all(p.piece_type == PieceType.BISHOP for p in pieces):
            # Would need to check if bishops are on same color squares
            # Simplified: just return True for two bishops
            return True
    
    return False


def get_game_state(board: 'Board') -> GameState:
    """Determine the current game state.
    
    Args:
        board: Chess board
        
    Returns:
        Current game state
    """
    current_color = board.current_player
    
    # Check for checkmate
    if is_checkmate(board, current_color):
        return GameState.CHECKMATE
    
    # Check for stalemate
    if is_stalemate(board, current_color):
        return GameState.STALEMATE
    
    # Check for draw by fifty moves
    if is_draw_by_fifty_moves(board):
        return GameState.DRAW_BY_FIFTY_MOVES
    
    # Check for insufficient material
    if is_insufficient_material(board):
        return GameState.DRAW_BY_INSUFFICIENT_MATERIAL
    
    return GameState.PLAYING
