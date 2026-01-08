"""Heuristic evaluation functions for chess positions."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..chess.board import Board


def evaluate_material(board: 'Board') -> int:
    """Evaluate material balance on the board.
    
    Args:
        board: Chess board
        
    Returns:
        Material score (positive favors white, negative favors black)
    """
    from ..chess.pieces import Color, PieceType
    
    score = 0
    
    for row in range(8):
        for col in range(8):
            piece = board.get_piece(row, col)
            if piece:
                value = piece.value
                if piece.color == Color.WHITE:
                    score += value
                else:
                    score -= value
    
    return score


def evaluate_position(board: 'Board') -> int:
    """Evaluate a chess position with multiple heuristics.
    
    Includes material, piece placement, mobility, etc.
    
    Args:
        board: Chess board
        
    Returns:
        Position score (positive favors white, negative favors black)
    """
    score = 0
    
    # Material evaluation
    score += evaluate_material(board)
    
    # Piece-square tables bonuses
    score += _evaluate_piece_placement(board)
    
    # Mobility bonus
    score += _evaluate_mobility(board)
    
    # King safety
    score += _evaluate_king_safety(board)
    
    return score


def _evaluate_piece_placement(board: 'Board') -> int:
    """Evaluate piece placement using simplified piece-square tables.
    
    Args:
        board: Chess board
        
    Returns:
        Placement bonus
    """
    from ..chess.pieces import Color, PieceType
    
    # Simplified pawn placement bonus (encourage center control)
    pawn_table = [
        [0,  0,  0,  0,  0,  0,  0,  0],
        [50, 50, 50, 50, 50, 50, 50, 50],
        [10, 10, 20, 30, 30, 20, 10, 10],
        [5,  5, 10, 25, 25, 10,  5,  5],
        [0,  0,  0, 20, 20,  0,  0,  0],
        [5, -5,-10,  0,  0,-10, -5,  5],
        [5, 10, 10,-20,-20, 10, 10,  5],
        [0,  0,  0,  0,  0,  0,  0,  0]
    ]
    
    # Knight placement bonus (encourage center)
    knight_table = [
        [-50,-40,-30,-30,-30,-30,-40,-50],
        [-40,-20,  0,  0,  0,  0,-20,-40],
        [-30,  0, 10, 15, 15, 10,  0,-30],
        [-30,  5, 15, 20, 20, 15,  5,-30],
        [-30,  0, 15, 20, 20, 15,  0,-30],
        [-30,  5, 10, 15, 15, 10,  5,-30],
        [-40,-20,  0,  5,  5,  0,-20,-40],
        [-50,-40,-30,-30,-30,-30,-40,-50]
    ]
    
    score = 0
    
    for row in range(8):
        for col in range(8):
            piece = board.get_piece(row, col)
            if piece:
                bonus = 0
                
                if piece.piece_type == PieceType.PAWN:
                    # Flip table for black
                    r = row if piece.color == Color.WHITE else 7 - row
                    bonus = pawn_table[r][col]
                elif piece.piece_type == PieceType.KNIGHT:
                    r = row if piece.color == Color.WHITE else 7 - row
                    bonus = knight_table[r][col]
                
                if piece.color == Color.WHITE:
                    score += bonus
                else:
                    score -= bonus
    
    return score


def _evaluate_mobility(board: 'Board') -> int:
    """Evaluate mobility (number of legal moves).
    
    Args:
        board: Chess board
        
    Returns:
        Mobility score
    """
    from ..chess.moves import MoveGenerator
    from ..chess.pieces import Color
    
    move_gen = MoveGenerator(board)
    
    # Count moves for both sides
    white_moves = len(move_gen.generate_legal_moves(Color.WHITE))
    black_moves = len(move_gen.generate_legal_moves(Color.BLACK))
    
    # Each move worth a small bonus
    return (white_moves - black_moves) * 10


def _evaluate_king_safety(board: 'Board') -> int:
    """Evaluate king safety.
    
    Args:
        board: Chess board
        
    Returns:
        King safety score
    """
    from ..chess.pieces import Color, PieceType
    
    score = 0
    
    # Simple king safety: penalize king in center in middlegame
    for color in [Color.WHITE, Color.BLACK]:
        king_pos = board.find_king(color)
        if king_pos:
            row, col = king_pos
            
            # Penalize king in center
            center_penalty = 0
            if 2 <= col <= 5:
                center_penalty = -30
            
            # Count pawn shield
            pawn_shield = 0
            if color == Color.WHITE and row >= 6:
                # Check pawns in front of king
                for dc in [-1, 0, 1]:
                    c = col + dc
                    if 0 <= c < 8:
                        piece = board.get_piece(row - 1, c)
                        if piece and piece.piece_type == PieceType.PAWN and piece.color == color:
                            pawn_shield += 1
            elif color == Color.BLACK and row <= 1:
                for dc in [-1, 0, 1]:
                    c = col + dc
                    if 0 <= c < 8:
                        piece = board.get_piece(row + 1, c)
                        if piece and piece.piece_type == PieceType.PAWN and piece.color == color:
                            pawn_shield += 1
            
            safety_score = pawn_shield * 10 + center_penalty
            
            if color == Color.WHITE:
                score += safety_score
            else:
                score -= safety_score
    
    return score
