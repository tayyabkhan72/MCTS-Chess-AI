"""Chess board representation and state management."""

from typing import List, Optional, Tuple
from .pieces import Piece, PieceType, Color
from .moves import Move


class Board:
    """Represents a chess board and game state."""
    
    def __init__(self):
        """Initialize an empty chess board."""
        self.board: List[List[Optional[Piece]]] = [[None for _ in range(8)] for _ in range(8)]
        self.current_player = Color.WHITE
        self.move_history: List[Tuple[Move, Optional[Piece], bool, Optional[Tuple[int, int]]]] = []
        self.en_passant_target: Optional[Tuple[int, int]] = None
        self.halfmove_clock = 0
        self.fullmove_number = 1
    
    def setup_initial_position(self):
        """Set up the standard chess starting position."""
        # Pawns
        for col in range(8):
            self.board[1][col] = Piece(PieceType.PAWN, Color.BLACK)
            self.board[6][col] = Piece(PieceType.PAWN, Color.WHITE)
        
        # Rooks
        self.board[0][0] = Piece(PieceType.ROOK, Color.BLACK)
        self.board[0][7] = Piece(PieceType.ROOK, Color.BLACK)
        self.board[7][0] = Piece(PieceType.ROOK, Color.WHITE)
        self.board[7][7] = Piece(PieceType.ROOK, Color.WHITE)
        
        # Knights
        self.board[0][1] = Piece(PieceType.KNIGHT, Color.BLACK)
        self.board[0][6] = Piece(PieceType.KNIGHT, Color.BLACK)
        self.board[7][1] = Piece(PieceType.KNIGHT, Color.WHITE)
        self.board[7][6] = Piece(PieceType.KNIGHT, Color.WHITE)
        
        # Bishops
        self.board[0][2] = Piece(PieceType.BISHOP, Color.BLACK)
        self.board[0][5] = Piece(PieceType.BISHOP, Color.BLACK)
        self.board[7][2] = Piece(PieceType.BISHOP, Color.WHITE)
        self.board[7][5] = Piece(PieceType.BISHOP, Color.WHITE)
        
        # Queens
        self.board[0][3] = Piece(PieceType.QUEEN, Color.BLACK)
        self.board[7][3] = Piece(PieceType.QUEEN, Color.WHITE)
        
        # Kings
        self.board[0][4] = Piece(PieceType.KING, Color.BLACK)
        self.board[7][4] = Piece(PieceType.KING, Color.WHITE)
    
    def get_piece(self, row: int, col: int) -> Optional[Piece]:
        """Get piece at position.
        
        Args:
            row: Row index (0-7)
            col: Column index (0-7)
            
        Returns:
            Piece at position or None
        """
        if 0 <= row < 8 and 0 <= col < 8:
            return self.board[row][col]
        return None
    
    def set_piece(self, row: int, col: int, piece: Optional[Piece]):
        """Set piece at position.
        
        Args:
            row: Row index (0-7)
            col: Column index (0-7)
            piece: Piece to place or None to clear
        """
        if 0 <= row < 8 and 0 <= col < 8:
            self.board[row][col] = piece
    
    def make_move(self, move: Move) -> bool:
        """Make a move on the board.
        
        Args:
            move: Move to make
            
        Returns:
            True if move was made successfully
        """
        from_row, from_col = move.from_pos
        to_row, to_col = move.to_pos
        
        piece = self.get_piece(from_row, from_col)
        if not piece:
            return False
        
        captured_piece = self.get_piece(to_row, to_col)
        old_en_passant = self.en_passant_target
        piece_had_moved = piece.has_moved
        
        # Store move in history
        self.move_history.append((move, captured_piece, piece_had_moved, old_en_passant))
        
        # Handle en passant capture
        if move.is_en_passant:
            capture_row = from_row
            captured_piece = self.get_piece(capture_row, to_col)
            self.set_piece(capture_row, to_col, None)
        
        # Handle castling
        if move.is_castling:
            # Move rook
            if to_col == 6:  # Kingside
                rook = self.get_piece(from_row, 7)
                self.set_piece(from_row, 7, None)
                self.set_piece(from_row, 5, rook)
                if rook:
                    rook.has_moved = True
            elif to_col == 2:  # Queenside
                rook = self.get_piece(from_row, 0)
                self.set_piece(from_row, 0, None)
                self.set_piece(from_row, 3, rook)
                if rook:
                    rook.has_moved = True
        
        # Make the move
        self.set_piece(to_row, to_col, piece)
        self.set_piece(from_row, from_col, None)
        piece.has_moved = True
        
        # Handle pawn promotion
        if move.promotion:
            promoted_piece = Piece(move.promotion, piece.color)
            promoted_piece.has_moved = True
            self.set_piece(to_row, to_col, promoted_piece)
        
        # Update en passant target
        self.en_passant_target = None
        if (piece.piece_type == PieceType.PAWN and 
            abs(to_row - from_row) == 2):
            self.en_passant_target = ((from_row + to_row) // 2, from_col)
        
        # Update halfmove clock
        if piece.piece_type == PieceType.PAWN or captured_piece:
            self.halfmove_clock = 0
        else:
            self.halfmove_clock += 1
        
        # Update fullmove number
        if self.current_player == Color.BLACK:
            self.fullmove_number += 1
        
        # Switch player
        self.current_player = self.current_player.opposite()
        
        move.captured_piece = captured_piece
        return True
    
    def unmake_move(self) -> bool:
        """Unmake the last move.
        
        Returns:
            True if a move was unmade
        """
        if not self.move_history:
            return False
        
        move, captured_piece, piece_had_moved, old_en_passant = self.move_history.pop()
        
        from_row, from_col = move.from_pos
        to_row, to_col = move.to_pos
        
        piece = self.get_piece(to_row, to_col)
        if not piece:
            return False
        
        # Restore piece position
        self.set_piece(from_row, from_col, piece)
        self.set_piece(to_row, to_col, captured_piece)
        piece.has_moved = piece_had_moved
        
        # Handle promotion undo
        if move.promotion:
            # Restore original pawn
            self.set_piece(from_row, from_col, Piece(PieceType.PAWN, piece.color))
            self.get_piece(from_row, from_col).has_moved = piece_had_moved
        
        # Handle en passant undo
        if move.is_en_passant:
            capture_row = from_row
            self.set_piece(capture_row, to_col, captured_piece)
            self.set_piece(to_row, to_col, None)
        
        # Handle castling undo
        if move.is_castling:
            if to_col == 6:  # Kingside
                rook = self.get_piece(from_row, 5)
                self.set_piece(from_row, 5, None)
                self.set_piece(from_row, 7, rook)
                if rook:
                    rook.has_moved = False
            elif to_col == 2:  # Queenside
                rook = self.get_piece(from_row, 3)
                self.set_piece(from_row, 3, None)
                self.set_piece(from_row, 0, rook)
                if rook:
                    rook.has_moved = False
        
        # Restore en passant target
        self.en_passant_target = old_en_passant
        
        # Switch player back
        self.current_player = self.current_player.opposite()
        
        # Update move counters
        if self.current_player == Color.BLACK:
            self.fullmove_number -= 1
        
        return True
    
    def find_king(self, color: Color) -> Optional[Tuple[int, int]]:
        """Find the king of the specified color.
        
        Args:
            color: Color of king to find
            
        Returns:
            Position tuple or None if not found
        """
        for row in range(8):
            for col in range(8):
                piece = self.get_piece(row, col)
                if (piece and piece.piece_type == PieceType.KING and 
                    piece.color == color):
                    return (row, col)
        return None
    
    def copy(self) -> 'Board':
        """Create a deep copy of the board.
        
        Returns:
            New Board instance with same state
        """
        new_board = Board()
        
        # Copy pieces
        for row in range(8):
            for col in range(8):
                piece = self.get_piece(row, col)
                if piece:
                    new_board.set_piece(row, col, piece.copy())
        
        # Copy state
        new_board.current_player = self.current_player
        new_board.en_passant_target = self.en_passant_target
        new_board.halfmove_clock = self.halfmove_clock
        new_board.fullmove_number = self.fullmove_number
        
        return new_board
    
    def to_fen(self) -> str:
        """Convert board to FEN notation.
        
        Returns:
            FEN string representing current position
        """
        fen_parts = []
        
        # Piece placement
        for row in range(8):
            empty_count = 0
            row_str = ""
            for col in range(8):
                piece = self.get_piece(row, col)
                if piece:
                    if empty_count > 0:
                        row_str += str(empty_count)
                        empty_count = 0
                    row_str += str(piece)
                else:
                    empty_count += 1
            if empty_count > 0:
                row_str += str(empty_count)
            fen_parts.append(row_str)
        
        fen = "/".join(fen_parts)
        
        # Active color
        fen += " w " if self.current_player == Color.WHITE else " b "
        
        # Castling rights (simplified - would need to track)
        fen += "KQkq "
        
        # En passant
        if self.en_passant_target:
            row, col = self.en_passant_target
            fen += f"{chr(ord('a') + col)}{8 - row} "
        else:
            fen += "- "
        
        # Halfmove and fullmove
        fen += f"{self.halfmove_clock} {self.fullmove_number}"
        
        return fen
    
    def __str__(self) -> str:
        """String representation of the board."""
        lines = []
        lines.append("  a b c d e f g h")
        for row in range(8):
            line = f"{8 - row} "
            for col in range(8):
                piece = self.get_piece(row, col)
                line += str(piece) if piece else "."
                line += " "
            line += f"{8 - row}"
            lines.append(line)
        lines.append("  a b c d e f g h")
        return "\n".join(lines)
