"""Chess pattern recognition utilities."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..chess.board import Board
    from ..chess.pieces import Piece, Color


def is_piece_developed(piece: 'Piece', row: int, col: int) -> bool:
    """Check if a piece has been developed from starting position.
    
    Args:
        piece: Chess piece
        row: Current row
        col: Current column
        
    Returns:
        True if piece is developed
    """
    from ..chess.pieces import PieceType, Color
    
    if piece.piece_type == PieceType.PAWN:
        start_row = 6 if piece.color == Color.WHITE else 1
        return row != start_row
    
    elif piece.piece_type == PieceType.KNIGHT:
        start_row = 7 if piece.color == Color.WHITE else 0
        start_cols = [1, 6]
        return row != start_row or col not in start_cols
    
    elif piece.piece_type == PieceType.BISHOP:
        start_row = 7 if piece.color == Color.WHITE else 0
        start_cols = [2, 5]
        return row != start_row or col not in start_cols
    
    elif piece.piece_type in [PieceType.ROOK, PieceType.QUEEN, PieceType.KING]:
        start_row = 7 if piece.color == Color.WHITE else 0
        return row != start_row
    
    return False


def count_developed_pieces(board: 'Board', color: 'Color') -> int:
    """Count number of developed pieces for a color.
    
    Args:
        board: Chess board
        color: Color to count for
        
    Returns:
        Number of developed pieces
    """
    count = 0
    
    for row in range(8):
        for col in range(8):
            piece = board.get_piece(row, col)
            if piece and piece.color == color:
                if is_piece_developed(piece, row, col):
                    count += 1
    
    return count


def has_castling_rights(board: 'Board', color: 'Color') -> bool:
    """Check if a color still has castling rights.
    
    Args:
        board: Chess board
        color: Color to check
        
    Returns:
        True if castling is still possible
    """
    from ..chess.pieces import PieceType
    
    king_pos = board.find_king(color)
    if not king_pos:
        return False
    
    king = board.get_piece(king_pos[0], king_pos[1])
    if not king or king.has_moved:
        return False
    
    # Check rooks
    row = king_pos[0]
    for col in [0, 7]:
        piece = board.get_piece(row, col)
        if piece and piece.piece_type == PieceType.ROOK and not piece.has_moved:
            return True
    
    return False


def is_endgame(board: 'Board') -> bool:
    """Determine if position is in endgame phase.
    
    Args:
        board: Chess board
        
    Returns:
        True if in endgame
    """
    from ..chess.pieces import PieceType
    
    # Count queens and minor pieces
    queens = 0
    minors = 0
    
    for row in range(8):
        for col in range(8):
            piece = board.get_piece(row, col)
            if piece:
                if piece.piece_type == PieceType.QUEEN:
                    queens += 1
                elif piece.piece_type in [PieceType.BISHOP, PieceType.KNIGHT]:
                    minors += 1
    
    # Endgame if no queens and few minors, or only one queen and no minors
    return (queens == 0 and minors <= 2) or (queens == 1 and minors == 0)
