# Monte Carlo Chess

A chess engine powered by Monte Carlo Tree Search (MCTS) algorithm, implemented in pure Python.

## 🎯 Features

- **Complete Chess Engine**: Full chess rules implementation including castling, en passant, promotion
- **MCTS AI**: Sophisticated Monte Carlo Tree Search algorithm with UCB1 selection
- **Multiple Game Modes**: Play against AI, watch AI vs AI, or play with another human
- **Configurable Difficulty**: Adjust AI strength by changing thinking time
- **Clean Architecture**: Well-organized, modular codebase with clear separation of concerns

## 🏗️ Project Structure

```
Monte Carlo Chess/
├── src/
│   ├── chess/          # Chess engine (board, moves, pieces, rules)
│   ├── mcts/           # Monte Carlo Tree Search implementation
│   ├── evaluation/     # Position evaluation heuristics
│   ├── game/           # Game management and player interfaces
│   └── utils/          # Configuration and utilities
├── examples/           # Example scripts and benchmarks
├── tests/              # Unit and integration tests
├── main.py            # Main entry point
└── requirements.txt    # Python dependencies
```

## 🚀 Quick Start

### Installation

1. Clone or download this repository
2. Install dependencies (if any - currently pure Python):

```bash
pip install -r requirements.txt
```

### Running the Game

**Play against AI (you are White):**

```bash
python main.py
```

**Play against AI (you are Black):**

```bash
python main.py --white-ai
```

**Watch AI vs AI:**

```bash
python main.py --mode ai-vs-ai
```

**Adjust AI difficulty:**

```bash
# Fast AI (0.5s thinking time)
python main.py --difficulty fast

# Normal AI (2s thinking time)
python main.py --difficulty normal

# Strong AI (5s thinking time)
python main.py --difficulty strong

# Custom thinking time
python main.py --ai-time 10.0
```

### How to Play

- Enter moves in algebraic notation: `e2e4` (from square to square)
- Type `help` to see all legal moves
- Type `quit` to exit the game

## 🧠 MCTS Algorithm

The Monte Carlo Tree Search algorithm works in four phases:

1. **Selection**: Traverse the tree using UCB1 formula to balance exploration/exploitation
2. **Expansion**: Add a new node for an unexplored move
3. **Simulation**: Play out a random game to completion
4. **Backpropagation**: Update win/visit statistics back up the tree

### UCB1 Formula

$$\text{UCB1} = \frac{w_i}{n_i} + c\sqrt{\frac{\ln N}{n_i}}$$

Where:

- $w_i$ = wins for node $i$
- $n_i$ = visits to node $i$
- $N$ = visits to parent node
- $c$ = exploration constant (typically $\sqrt{2}$)

## 📊 Examples

### Basic Game

```bash
python examples/basic_game.py
```

### Performance Benchmark

```bash
python examples/benchmark.py
```

## 🎮 Game Modes

- **human-vs-ai**: Play against the MCTS AI
- **ai-vs-ai**: Watch two AI players compete
- **human-vs-human**: Two-player local game

## ⚙️ Configuration

The AI can be configured via command-line arguments or by modifying `src/utils/config.py`:

- **mcts_time_limit**: Time limit for MCTS search (seconds)
- **mcts_exploration_constant**: UCB1 exploration parameter
- **simulation_max_moves**: Maximum moves in random playout

## 🔧 Architecture

### Chess Engine (`src/chess/`)

- `board.py`: Board representation and state management
- `moves.py`: Move generation and validation
- `pieces.py`: Piece definitions and logic
- `rules.py`: Game rules (checkmate, stalemate, draws)

### MCTS (`src/mcts/`)

- `node.py`: Tree node with UCB1 calculations
- `tree.py`: Tree structure and management
- `search.py`: Main MCTS search loop
- `selection.py`: Selection phase
- `expansion.py`: Expansion phase
- `simulation.py`: Random playout simulation
- `backpropagation.py`: Result propagation

### Evaluation (`src/evaluation/`)

- `heuristics.py`: Position evaluation functions
- `patterns.py`: Chess pattern recognition

### Game Management (`src/game/`)

- `manager.py`: Game flow control
- `player.py`: Player interfaces (Human, AI)

## 🧪 Testing

Run tests with:

```bash
python -m pytest tests/
```

## 📈 Performance

The MCTS engine performance scales with thinking time:

- **0.5s**: ~500-1000 iterations, suitable for quick games
- **2.0s**: ~2000-4000 iterations, balanced strength
- **5.0s**: ~5000-10000 iterations, strong play

Performance depends on hardware and position complexity.

## 🎯 Future Improvements

- [ ] Neural network evaluation instead of random playouts
- [ ] Opening book integration
- [ ] Endgame tablebase support
- [ ] Parallel tree search (multi-threading)
- [ ] FEN import/export
- [ ] PGN game notation support
- [ ] GUI interface
- [ ] Transposition table

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions welcome! Feel free to:

- Report bugs
- Suggest features
- Submit pull requests
- Improve documentation

## 📚 References

- Monte Carlo Tree Search: [Wikipedia](https://en.wikipedia.org/wiki/Monte_Carlo_tree_search)
- UCB1 Algorithm: Auer, P., Cesa-Bianchi, N., & Fischer, P. (2002)
- Chess Programming Wiki: [chessprogramming.org](https://www.chessprogramming.org/)

## 👨‍💻 Author

Built with ❤️ using Python and Monte Carlo Tree Search

---

**Enjoy playing chess with MCTS! 🎉**
