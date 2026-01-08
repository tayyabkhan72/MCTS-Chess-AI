# Monte Carlo Chess - Architecture Documentation

## System Architecture

### Overview

Monte Carlo Chess is structured as a modular chess engine with an MCTS-based AI. The architecture follows clean separation of concerns with distinct layers:

1. **Chess Engine Layer** - Core chess logic
2. **AI/Search Layer** - Monte Carlo Tree Search implementation
3. **Evaluation Layer** - Position assessment
4. **Game Management Layer** - User interaction and game flow
5. **Utility Layer** - Configuration and helpers

## Component Descriptions

### 1. Chess Engine (`src/chess/`)

#### Board (`board.py`)

- Maintains 8x8 board representation
- Tracks game state (current player, castling rights, en passant)
- Move history management
- Board copying for search
- FEN notation support

#### Moves (`moves.py`)

- Move representation with metadata
- Legal move generation for all piece types
- Move validation
- Special move handling (castling, en passant, promotion)
- Attack detection for check/checkmate

#### Pieces (`pieces.py`)

- Piece type definitions
- Color management
- Material values
- Piece creation from FEN symbols

#### Rules (`rules.py`)

- Checkmate detection
- Stalemate detection
- Draw conditions (50-move rule, insufficient material)
- Game state management

### 2. MCTS Layer (`src/mcts/`)

#### Node (`node.py`)

- Tree node representation
- UCB1 score calculation
- Win rate tracking
- Child selection
- Backpropagation logic

#### Tree (`tree.py`)

- Tree structure management
- Root node handling
- Tree advancement after moves
- Statistics collection

#### Search (`search.py`)

- Main MCTS loop
- Time management
- Iteration control
- Best move selection
- Statistics reporting

#### MCTS Phases

- **Selection** (`selection.py`): UCB1-based traversal
- **Expansion** (`expansion.py`): Node creation
- **Simulation** (`simulation.py`): Random playout
- **Backpropagation** (`backpropagation.py`): Result propagation

### 3. Evaluation Layer (`src/evaluation/`)

#### Heuristics (`heuristics.py`)

- Material counting
- Piece placement evaluation
- Mobility assessment
- King safety evaluation
- Piece-square tables

#### Patterns (`patterns.py`)

- Development detection
- Endgame recognition
- Castling rights checking
- Common pattern recognition

### 4. Game Management (`src/game/`)

#### Manager (`manager.py`)

- Game loop control
- Move validation and execution
- Game state monitoring
- Player coordination

#### Player (`player.py`)

- Abstract player interface
- Human player (console input)
- AI player (MCTS integration)

### 5. Utilities (`src/utils/`)

#### Config (`config.py`)

- Configuration presets
- Parameter management
- Difficulty settings

#### Logger (`logger.py`)

- Logging setup
- Debug output

## Data Flow

```
User Input → GameManager → Board → MoveGenerator → Legal Moves
                ↓
         AIPlayer → MCTSSearch → MCTS Loop
                                    ↓
                        [Selection → Expansion → Simulation → Backpropagation]
                                    ↓
                              Best Move ← Statistics
```

## MCTS Algorithm Flow

```
1. Selection Phase:
   - Start at root
   - Select child with highest UCB1 score
   - Repeat until leaf node reached

2. Expansion Phase:
   - If leaf is not terminal
   - Select random untried move
   - Create new child node

3. Simulation Phase:
   - Play random moves from position
   - Continue until game ends or move limit
   - Return result (win/draw/loss)

4. Backpropagation Phase:
   - Update node statistics
   - Propagate result to root
   - Flip result for opponent at each level
```

## Key Design Decisions

### 1. Pure Python Implementation

- No external dependencies for core functionality
- Easy deployment and understanding
- Trade-off: performance vs simplicity

### 2. Board Copying for Search

- Each node maintains its own board copy
- Simplifies implementation
- Memory overhead acceptable for reasonable search depths

### 3. UCB1 Selection

- Proven MCTS selection strategy
- Balances exploration and exploitation
- Configurable exploration constant

### 4. Random Playouts

- Simple simulation policy
- Can be enhanced with heuristics
- Good baseline performance

### 5. Modular Architecture

- Easy to extend and modify
- Clear separation of concerns
- Facilitates testing

## Performance Considerations

### Time Complexity

- Move generation: O(n) where n = number of pieces
- MCTS iteration: O(log d) selection + O(m) simulation
- Tree size grows exponentially with depth

### Space Complexity

- Board representation: O(1) - fixed 8x8 grid
- Tree storage: O(nodes created)
- Each node: ~200 bytes (board copy + metadata)

### Optimizations

- Early termination in simulation
- Incremental move generation
- Tree reuse between moves
- Lazy evaluation where possible

## Extension Points

### Easy to Add

- New evaluation heuristics
- Different simulation policies
- Opening book
- Position caching

### Moderate Complexity

- Neural network evaluation
- Parallel tree search
- Transposition tables
- FEN/PGN import/export

### Challenging

- NNUE evaluation
- GPU acceleration
- Distributed search
- Endgame tablebases

## Testing Strategy

### Unit Tests

- Individual component testing
- Move generation validation
- Rule enforcement
- Evaluation functions

### Integration Tests

- Full game playthrough
- MCTS search validation
- Edge case handling

### Performance Tests

- Benchmark suite
- Regression testing
- Memory profiling
