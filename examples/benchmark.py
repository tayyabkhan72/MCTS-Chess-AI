"""Benchmark MCTS performance."""

import time
from src.chess.board import Board
from src.mcts.search import MCTSSearch


def benchmark_search(time_limits=[0.5, 1.0, 2.0, 5.0]):
    """Benchmark MCTS at different time limits.
    
    Args:
        time_limits: List of time limits to test
    """
    print("MCTS Performance Benchmark")
    print("=" * 60)
    
    # Set up initial position
    board = Board()
    board.setup_initial_position()
    
    print("Starting position:")
    print(board)
    print()
    
    for time_limit in time_limits:
        print(f"\nBenchmark: {time_limit}s thinking time")
        print("-" * 60)
        
        mcts = MCTSSearch(exploration_constant=1.41)
        
        start = time.time()
        move = mcts.search(board, time_limit=time_limit)
        elapsed = time.time() - start
        
        stats = mcts.get_statistics()
        
        print(f"Time: {elapsed:.3f}s")
        print(f"Best move: {move}")
        print(f"Total nodes: {stats['total_nodes']:,}")
        print(f"Root visits: {stats['root_visits']:,}")
        print(f"Iterations/second: {stats['root_visits']/elapsed:.0f}")
        print(f"Win rate: {stats['root_win_rate']:.3f}")


def benchmark_positions():
    """Benchmark MCTS on various positions."""
    print("\nPosition-specific Benchmarks")
    print("=" * 60)
    
    positions = [
        ("Starting position", None),
        # Add more test positions here
    ]
    
    for name, fen in positions:
        print(f"\n{name}")
        print("-" * 60)
        
        board = Board()
        if fen:
            # Would need FEN parsing implementation
            pass
        else:
            board.setup_initial_position()
        
        mcts = MCTSSearch()
        move = mcts.search(board, time_limit=2.0)
        stats = mcts.get_statistics()
        
        print(f"Best move: {move}")
        print(f"Nodes searched: {stats['total_nodes']:,}")


if __name__ == "__main__":
    benchmark_search([0.5, 1.0, 2.0])
    print("\n" + "=" * 60)
    print("Benchmark complete!")
