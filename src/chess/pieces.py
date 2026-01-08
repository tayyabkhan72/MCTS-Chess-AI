"""Chess piece definitions and basic logic."""

from enum import Enum
from typing import Optional


class Color(Enum):
    """Chess piece colors."""
    WHITE = 1
    BLACK = -1
    
    def opposite(self):
        """Return the opposite color."""
        return Color.BLACK if self == Color.WHITE else Color.WHITE


class PieceType(Enum):
    """Chess piece types."""
    PAWN = 'P'
    KNIGHT = 'N'
    BISHOP = 'B'
    ROOK = 'R'
    QUEEN = 'Q'
    KING = 'K'


class Piece:
    """Represents a chess piece."""
    
    # Piece values for basic evaluation
    VALUES = {
        PieceType.PAWN: 100,
        PieceType.KNIGHT: 320,
        PieceType.BISHOP: 330,
        PieceType.ROOK: 500,
        PieceType.QUEEN: 900,
        PieceType.KING: 20000
    }
    
    def __init__(self, piece_type: PieceType, color: Color):
        """Initialize a piece.
        
        Args:
            piece_type: Type of the piece
            color: Color of the piece
        """
        self.piece_type = piece_type
        self.color = color
        self.has_moved = False
    
    def __str__(self) -> str:
        """String representation of the piece."""
        symbol = self.piece_type.value
        return symbol if self.color == Color.WHITE else symbol.lower()
    
    def __repr__(self) -> str:
        """Detailed representation."""
        return f"Piece({self.piece_type.name}, {self.color.name})"
    
    @property
    def value(self) -> int:
        """Return the material value of this piece."""
        return self.VALUES[self.piece_type]
    
    @staticmethod
    def from_symbol(symbol: str) -> Optional['Piece']:
        """Create a piece from a FEN symbol.
        
        Args:
            symbol: Single character FEN symbol
            
        Returns:
            Piece instance or None if invalid symbol
        """
        if not symbol or symbol == ' ':
            return None
            
        color = Color.WHITE if symbol.isupper() else Color.BLACK
        symbol_upper = symbol.upper()
        
        piece_map = {
            'P': PieceType.PAWN,
            'N': PieceType.KNIGHT,
            'B': PieceType.BISHOP,
            'R': PieceType.ROOK,
            'Q': PieceType.QUEEN,
            'K': PieceType.KING
        }
        
        piece_type = piece_map.get(symbol_upper)
        if piece_type:
            return Piece(piece_type, color)
        return None
    
    def copy(self) -> 'Piece':
        """Create a copy of this piece."""
        piece = Piece(self.piece_type, self.color)
        piece.has_moved = self.has_moved
        return piece
