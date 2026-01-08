"""Configuration settings for Monte Carlo Chess."""

from dataclasses import dataclass


@dataclass
class Config:
    """Configuration for MCTS chess engine."""
    
    # MCTS parameters
    mcts_time_limit: float = 2.0
    mcts_exploration_constant: float = 1.41
    mcts_max_iterations: int = None
    
    # Simulation parameters
    simulation_max_moves: int = 200
    
    # Display settings
    verbose: bool = True
    show_board: bool = True
    show_statistics: bool = True
    
    # Game settings
    starting_fen: str = None  # None for standard starting position
    
    @classmethod
    def default(cls) -> 'Config':
        """Get default configuration.
        
        Returns:
            Default config instance
        """
        return cls()
    
    @classmethod
    def fast(cls) -> 'Config':
        """Get fast configuration (quick games).
        
        Returns:
            Fast config instance
        """
        return cls(
            mcts_time_limit=0.5,
            mcts_exploration_constant=1.41
        )
    
    @classmethod
    def strong(cls) -> 'Config':
        """Get strong configuration (longer thinking time).
        
        Returns:
            Strong config instance
        """
        return cls(
            mcts_time_limit=5.0,
            mcts_exploration_constant=1.41
        )
    
    @classmethod
    def tournament(cls) -> 'Config':
        """Get tournament configuration.
        
        Returns:
            Tournament config instance
        """
        return cls(
            mcts_time_limit=10.0,
            mcts_exploration_constant=1.41,
            verbose=False,
            show_board=False
        )
