"""Chess move generation and validation."""

from typing import List, Tuple, Optional, TYPE_CHECKING
from .pieces import Piece, PieceType, Color

if TYPE_CHECKING:
    from .board import Board


class Move:
    """Represents a chess move."""
    
    def __init__(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int], 
                 promotion: Optional[PieceType] = None, is_castling: bool = False,
                 is_en_passant: bool = False):
        """Initialize a move.
        
        Args:
            from_pos: Starting position (row, col)
            to_pos: Ending position (row, col)
            promotion: Piece type to promote to (for pawn promotion)
            is_castling: Whether this is a castling move
            is_en_passant: Whether this is an en passant capture
        """
        self.from_pos = from_pos
        self.to_pos = to_pos
        self.promotion = promotion
        self.is_castling = is_castling
        self.is_en_passant = is_en_passant
        self.captured_piece: Optional[Piece] = None
    
    def __str__(self) -> str:
        """Return algebraic notation of the move."""
        from_str = self._pos_to_algebraic(self.from_pos)
        to_str = self._pos_to_algebraic(self.to_pos)
        
        result = f"{from_str}{to_str}"
        if self.promotion:
            result += self.promotion.value.lower()
        return result
    
    def __repr__(self) -> str:
        """Detailed representation."""
        return f"Move({self.from_pos} -> {self.to_pos})"
    
    def __eq__(self, other) -> bool:
        """Check if two moves are equal."""
        if not isinstance(other, Move):
            return False
        return (self.from_pos == other.from_pos and 
                self.to_pos == other.to_pos and
                self.promotion == other.promotion)
    
    def __hash__(self) -> int:
        """Hash for using moves in sets/dicts."""
        return hash((self.from_pos, self.to_pos, self.promotion))
    
    @staticmethod
    def _pos_to_algebraic(pos: Tuple[int, int]) -> str:
        """Convert (row, col) to algebraic notation."""
        row, col = pos
        return f"{chr(ord('a') + col)}{8 - row}"
    
    @staticmethod
    def from_algebraic(move_str: str) -> 'Move':
        """Create a move from algebraic notation (e.g., 'e2e4')."""
        from_col = ord(move_str[0]) - ord('a')
        from_row = 8 - int(move_str[1])
        to_col = ord(move_str[2]) - ord('a')
        to_row = 8 - int(move_str[3])
        
        promotion = None
        if len(move_str) > 4:
            promo_map = {'q': PieceType.QUEEN, 'r': PieceType.ROOK,
                        'b': PieceType.BISHOP, 'n': PieceType.KNIGHT}
            promotion = promo_map.get(move_str[4].lower())
        
        return Move((from_row, from_col), (to_row, to_col), promotion)


class MoveGenerator:
    """Generates legal moves for chess positions."""
    
    def __init__(self, board: 'Board'):
        """Initialize move generator.
        
        Args:
            board: Chess board instance
        """
        self.board = board
    
    def generate_legal_moves(self, color: Color) -> List[Move]:
        """Generate all legal moves for a given color.
        
        Args:
            color: Color to generate moves for
            
        Returns:
            List of legal moves
        """
        pseudo_legal_moves = self._generate_pseudo_legal_moves(color)
        legal_moves = []
        
        for move in pseudo_legal_moves:
            if self._is_legal_move(move):
                legal_moves.append(move)
        
        return legal_moves
    
    def _generate_pseudo_legal_moves(self, color: Color) -> List[Move]:
        """Generate pseudo-legal moves (may leave king in check)."""
        moves = []
        
        for row in range(8):
            for col in range(8):
                piece = self.board.get_piece(row, col)
                if piece and piece.color == color:
                    moves.extend(self._generate_piece_moves(row, col, piece))
        
        return moves
    
    def _generate_piece_moves(self, row: int, col: int, piece: Piece) -> List[Move]:
        """Generate moves for a specific piece."""
        if piece.piece_type == PieceType.PAWN:
            return self._generate_pawn_moves(row, col, piece)
        elif piece.piece_type == PieceType.KNIGHT:
            return self._generate_knight_moves(row, col, piece)
        elif piece.piece_type == PieceType.BISHOP:
            return self._generate_bishop_moves(row, col, piece)
        elif piece.piece_type == PieceType.ROOK:
            return self._generate_rook_moves(row, col, piece)
        elif piece.piece_type == PieceType.QUEEN:
            return self._generate_queen_moves(row, col, piece)
        elif piece.piece_type == PieceType.KING:
            return self._generate_king_moves(row, col, piece)
        return []
    
    def _generate_pawn_moves(self, row: int, col: int, piece: Piece) -> List[Move]:
        """Generate pawn moves."""
        moves = []
        direction = -1 if piece.color == Color.WHITE else 1
        start_row = 6 if piece.color == Color.WHITE else 1
        promotion_row = 0 if piece.color == Color.WHITE else 7
        
        # Forward move
        new_row = row + direction
        if 0 <= new_row < 8 and not self.board.get_piece(new_row, col):
            if new_row == promotion_row:
                # Promotion
                for promo_type in [PieceType.QUEEN, PieceType.ROOK, 
                                  PieceType.BISHOP, PieceType.KNIGHT]:
                    moves.append(Move((row, col), (new_row, col), promo_type))
            else:
                moves.append(Move((row, col), (new_row, col)))
            
            # Double forward from start
            if row == start_row:
                double_row = row + 2 * direction
                if not self.board.get_piece(double_row, col):
                    moves.append(Move((row, col), (double_row, col)))
        
        # Captures
        for dc in [-1, 1]:
            new_col = col + dc
            if 0 <= new_row < 8 and 0 <= new_col < 8:
                target = self.board.get_piece(new_row, new_col)
                if target and target.color != piece.color:
                    if new_row == promotion_row:
                        for promo_type in [PieceType.QUEEN, PieceType.ROOK,
                                          PieceType.BISHOP, PieceType.KNIGHT]:
                            moves.append(Move((row, col), (new_row, new_col), promo_type))
                    else:
                        moves.append(Move((row, col), (new_row, new_col)))
                # En passant
                elif self.board.en_passant_target == (new_row, new_col):
                    moves.append(Move((row, col), (new_row, new_col), is_en_passant=True))
        
        return moves
    
    def _generate_knight_moves(self, row: int, col: int, piece: Piece) -> List[Move]:
        """Generate knight moves."""
        moves = []
        knight_offsets = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
                         (1, -2), (1, 2), (2, -1), (2, 1)]
        
        for dr, dc in knight_offsets:
            new_row, new_col = row + dr, col + dc
            if 0 <= new_row < 8 and 0 <= new_col < 8:
                target = self.board.get_piece(new_row, new_col)
                if not target or target.color != piece.color:
                    moves.append(Move((row, col), (new_row, new_col)))
        
        return moves
    
    def _generate_sliding_moves(self, row: int, col: int, piece: Piece, 
                                directions: List[Tuple[int, int]]) -> List[Move]:
        """Generate moves for sliding pieces (bishop, rook, queen)."""
        moves = []
        
        for dr, dc in directions:
            new_row, new_col = row + dr, col + dc
            while 0 <= new_row < 8 and 0 <= new_col < 8:
                target = self.board.get_piece(new_row, new_col)
                if not target:
                    moves.append(Move((row, col), (new_row, new_col)))
                elif target.color != piece.color:
                    moves.append(Move((row, col), (new_row, new_col)))
                    break
                else:
                    break
                new_row += dr
                new_col += dc
        
        return moves
    
    def _generate_bishop_moves(self, row: int, col: int, piece: Piece) -> List[Move]:
        """Generate bishop moves."""
        return self._generate_sliding_moves(row, col, piece,
                                           [(-1, -1), (-1, 1), (1, -1), (1, 1)])
    
    def _generate_rook_moves(self, row: int, col: int, piece: Piece) -> List[Move]:
        """Generate rook moves."""
        return self._generate_sliding_moves(row, col, piece,
                                           [(-1, 0), (1, 0), (0, -1), (0, 1)])
    
    def _generate_queen_moves(self, row: int, col: int, piece: Piece) -> List[Move]:
        """Generate queen moves."""
        return self._generate_sliding_moves(row, col, piece,
                                           [(-1, -1), (-1, 1), (1, -1), (1, 1),
                                            (-1, 0), (1, 0), (0, -1), (0, 1)])
    
    def _generate_king_moves(self, row: int, col: int, piece: Piece) -> List[Move]:
        """Generate king moves including castling."""
        moves = []
        
        # Normal king moves
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < 8 and 0 <= new_col < 8:
                    target = self.board.get_piece(new_row, new_col)
                    if not target or target.color != piece.color:
                        moves.append(Move((row, col), (new_row, new_col)))
        
        # Castling
        if not piece.has_moved:
            moves.extend(self._generate_castling_moves(row, col, piece))
        
        return moves
    
    def _generate_castling_moves(self, row: int, col: int, piece: Piece) -> List[Move]:
        """Generate castling moves."""
        moves = []
        
        # Kingside castling
        rook = self.board.get_piece(row, 7)
        if (rook and rook.piece_type == PieceType.ROOK and 
            not rook.has_moved and rook.color == piece.color):
            if (not self.board.get_piece(row, 5) and 
                not self.board.get_piece(row, 6)):
                if not self._is_square_attacked(row, col, piece.color.opposite()):
                    if not self._is_square_attacked(row, 5, piece.color.opposite()):
                        if not self._is_square_attacked(row, 6, piece.color.opposite()):
                            moves.append(Move((row, col), (row, 6), is_castling=True))
        
        # Queenside castling
        rook = self.board.get_piece(row, 0)
        if (rook and rook.piece_type == PieceType.ROOK and 
            not rook.has_moved and rook.color == piece.color):
            if (not self.board.get_piece(row, 1) and 
                not self.board.get_piece(row, 2) and
                not self.board.get_piece(row, 3)):
                if not self._is_square_attacked(row, col, piece.color.opposite()):
                    if not self._is_square_attacked(row, 3, piece.color.opposite()):
                        if not self._is_square_attacked(row, 2, piece.color.opposite()):
                            moves.append(Move((row, col), (row, 2), is_castling=True))
        
        return moves
    
    def _is_legal_move(self, move: Move) -> bool:
        """Check if a move is legal (doesn't leave king in check)."""
        # Make the move
        self.board.make_move(move)
        
        # Check if king is in check
        moving_color = self.board.current_player.opposite()
        king_pos = self.board.find_king(moving_color)
        
        is_legal = True
        if king_pos:
            is_legal = not self._is_square_attacked(king_pos[0], king_pos[1], 
                                                    moving_color.opposite())
        
        # Unmake the move
        self.board.unmake_move()
        
        return is_legal
    
    def _is_square_attacked(self, row: int, col: int, by_color: Color) -> bool:
        """Check if a square is attacked by pieces of given color."""
        # Check for pawn attacks
        pawn_direction = 1 if by_color == Color.WHITE else -1
        for dc in [-1, 1]:
            r, c = row + pawn_direction, col + dc
            if 0 <= r < 8 and 0 <= c < 8:
                piece = self.board.get_piece(r, c)
                if (piece and piece.color == by_color and 
                    piece.piece_type == PieceType.PAWN):
                    return True
        
        # Check for knight attacks
        knight_offsets = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
                         (1, -2), (1, 2), (2, -1), (2, 1)]
        for dr, dc in knight_offsets:
            r, c = row + dr, col + dc
            if 0 <= r < 8 and 0 <= c < 8:
                piece = self.board.get_piece(r, c)
                if (piece and piece.color == by_color and 
                    piece.piece_type == PieceType.KNIGHT):
                    return True
        
        # Check for sliding piece attacks
        # Diagonal (bishop, queen)
        for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
            r, c = row + dr, col + dc
            while 0 <= r < 8 and 0 <= c < 8:
                piece = self.board.get_piece(r, c)
                if piece:
                    if (piece.color == by_color and 
                        piece.piece_type in [PieceType.BISHOP, PieceType.QUEEN]):
                        return True
                    break
                r += dr
                c += dc
        
        # Straight (rook, queen)
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            r, c = row + dr, col + dc
            while 0 <= r < 8 and 0 <= c < 8:
                piece = self.board.get_piece(r, c)
                if piece:
                    if (piece.color == by_color and 
                        piece.piece_type in [PieceType.ROOK, PieceType.QUEEN]):
                        return True
                    break
                r += dr
                c += dc
        
        # Check for king attacks
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                r, c = row + dr, col + dc
                if 0 <= r < 8 and 0 <= c < 8:
                    piece = self.board.get_piece(r, c)
                    if (piece and piece.color == by_color and 
                        piece.piece_type == PieceType.KING):
                        return True
        
        return False
