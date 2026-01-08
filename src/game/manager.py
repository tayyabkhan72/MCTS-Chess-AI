"""Chess game flow management."""

from typing import Optional
from ..chess.board import Board
from ..chess.moves import Move, MoveGenerator
from ..chess.rules import get_game_state, GameState
from ..chess.pieces import Color
from .player import Player


class GameManager:
    """Manages chess game flow and state."""
    
    def __init__(self, white_player: Player, black_player: Player):
        """Initialize game manager.
        
        Args:
            white_player: Player controlling white pieces
            black_player: Player controlling black pieces
        """
        self.board = Board()
        self.board.setup_initial_position()
        
        self.white_player = white_player
        self.black_player = black_player
        
        self.game_state = GameState.PLAYING
        self.move_history = []
    
    def play_game(self, verbose: bool = True) -> GameState:
        """Play a complete game.
        
        Args:
            verbose: Whether to print game progress
            
        Returns:
            Final game state
        """
        if verbose:
            print("Starting new chess game!")
            print(self.board)
            print()
        
        move_number = 1
        
        while self.game_state == GameState.PLAYING:
            # Get current player
            current_player = (self.white_player if self.board.current_player == Color.WHITE 
                            else self.black_player)
            
            if verbose:
                color_name = "White" if self.board.current_player == Color.WHITE else "Black"
                print(f"\nMove {move_number} - {color_name} to move")
            
            # Get move from player
            move = current_player.get_move(self.board)
            
            if not move:
                if verbose:
                    print("No valid move available!")
                break
            
            # Make move
            if self.make_move(move):
                if verbose:
                    print(f"Move: {move}")
                    print(self.board)
                
                if self.board.current_player == Color.WHITE:
                    move_number += 1
            else:
                if verbose:
                    print(f"Illegal move: {move}")
                break
            
            # Check game state
            self.game_state = get_game_state(self.board)
        
        # Game over
        if verbose:
            print(f"\n{'='*50}")
            print(f"Game Over: {self.game_state.value}")
            
            if self.game_state == GameState.CHECKMATE:
                winner = "Black" if self.board.current_player == Color.WHITE else "White"
                print(f"Winner: {winner}")
            
            print(f"Total moves: {len(self.move_history)}")
            print(f"{'='*50}")
        
        return self.game_state
    
    def make_move(self, move: Move) -> bool:
        """Make a move on the board.
        
        Args:
            move: Move to make
            
        Returns:
            True if move was legal and made
        """
        # Validate move is legal
        move_gen = MoveGenerator(self.board)
        legal_moves = move_gen.generate_legal_moves(self.board.current_player)
        
        if move not in legal_moves:
            return False
        
        # Make the move
        success = self.board.make_move(move)
        if success:
            self.move_history.append(move)
        
        return success
    
    def get_legal_moves(self) -> list:
        """Get all legal moves in current position.
        
        Returns:
            List of legal moves
        """
        move_gen = MoveGenerator(self.board)
        return move_gen.generate_legal_moves(self.board.current_player)
    
    def reset(self):
        """Reset game to initial position."""
        self.board = Board()
        self.board.setup_initial_position()
        self.game_state = GameState.PLAYING
        self.move_history = []
