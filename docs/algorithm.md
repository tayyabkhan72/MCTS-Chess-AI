# Monte Carlo Tree Search Algorithm

## Overview

Monte Carlo Tree Search (MCTS) is a heuristic search algorithm for decision-making processes. It builds a search tree incrementally and asymmetrically, focusing computational effort on more promising variations.

## Algorithm Components

### 1. The Search Tree

Each node in the tree represents a game state and contains:

- **Board State**: Current position
- **Statistics**: Visit count, win count, draw count
- **Parent/Children**: Tree structure
- **Move**: Move that led to this position
- **Untried Moves**: Moves not yet explored

### 2. Node Selection (UCB1)

The Upper Confidence Bound (UCB1) formula balances exploration and exploitation:

$$\text{UCB1}(node) = \frac{w_i}{n_i} + c \cdot \sqrt{\frac{\ln N}{n_i}}$$

Where:

- $w_i$ = wins for node $i$ (draws count as 0.5)
- $n_i$ = number of visits to node $i$
- $N$ = number of visits to parent node
- $c$ = exploration constant (typically $\sqrt{2} \approx 1.41$)

**Components:**

- **Exploitation term** ($\frac{w_i}{n_i}$): Favors nodes with high win rate
- **Exploration term** ($c \cdot \sqrt{\frac{\ln N}{n_i}}$): Favors less-visited nodes

### 3. Four Phases

#### Phase 1: Selection

```python
def select(node):
    while node.is_fully_expanded and not node.is_terminal:
        node = node.select_best_child()  # Highest UCB1
    return node
```

Traverse tree from root to leaf, selecting children with highest UCB1 score.

#### Phase 2: Expansion

```python
def expand(node):
    if node.is_terminal:
        return node

    untried_move = random.choice(node.untried_moves)
    child = node.add_child(untried_move)
    return child
```

Add one new child for an untried move.

#### Phase 3: Simulation (Playout)

```python
def simulate(board):
    while not game_over:
        move = random.choice(legal_moves)
        board.make_move(move)

    return result  # 1.0 for win, 0.5 for draw, 0.0 for loss
```

Play random moves until game ends, return result.

#### Phase 4: Backpropagation

```python
def backpropagate(node, result):
    while node is not None:
        node.visits += 1
        node.wins += result
        result = 1.0 - result  # Flip for opponent
        node = node.parent
```

Update statistics from leaf to root, alternating perspective.

## Main MCTS Loop

```python
def mcts_search(board, time_limit):
    root = MCTSNode(board)

    start_time = time.now()
    while time.now() - start_time < time_limit:
        # 1. Selection
        leaf = select(root)

        # 2. Expansion
        node = expand(leaf)

        # 3. Simulation
        result = simulate(node.board)

        # 4. Backpropagation
        backpropagate(node, result)

    # Return most visited child
    return root.most_visited_child()
```

## Key Concepts

### Exploration vs Exploitation

The exploration constant $c$ controls the trade-off:

- **High $c$**: More exploration, broader search
- **Low $c$**: More exploitation, deeper search
- **Typical value**: $\sqrt{2} \approx 1.41$

### Asymmetric Tree Growth

Unlike minimax, MCTS grows the tree asymmetrically:

- More computational effort on promising lines
- Less effort on unpromising variations
- Tree shape reflects position evaluation

### Convergence

As iterations increase:

- Visit counts concentrate on best moves
- Win rates become more accurate
- UCB1 scores converge
- Best move emerges clearly

## MCTS vs Traditional Search

| Aspect          | MCTS       | Minimax/Alpha-Beta |
| --------------- | ---------- | ------------------ |
| Tree Growth     | Asymmetric | Symmetric          |
| Evaluation      | Simulation | Heuristic          |
| Anytime         | Yes        | No                 |
| Memory          | High       | Moderate           |
| Parallelization | Easy       | Difficult          |

## Advantages of MCTS

1. **No Evaluation Function**: Uses simulation instead
2. **Anytime Algorithm**: Can return best move at any time
3. **Domain Knowledge Optional**: Works with just rules
4. **Handles Large Branching**: Focuses on promising moves
5. **Easy to Parallelize**: Multiple simulations independent

## Disadvantages

1. **Memory Intensive**: Stores entire tree
2. **Slow Convergence**: Needs many iterations
3. **Weak in Tactical Positions**: Random playouts miss forced sequences
4. **No Pruning**: Can't eliminate bad moves early

## Enhancements

### Better Simulation Policy

Instead of random playouts:

- Use evaluation heuristics
- Prioritize captures and checks
- Progressive widening

### RAVE (Rapid Action Value Estimation)

Share statistics across similar positions.

### Tree Reuse

Keep subtree when opponent makes expected move.

### Progressive Widening

Initially consider only subset of moves.

### Neural Network Evaluation

Replace random playouts with learned evaluation (like AlphaGo).

## MCTS in Chess

### Challenges

- **Large branching factor**: ~35 legal moves average
- **Long games**: ~40 moves to completion
- **Tactical complexity**: Random playouts miss tactics

### Solutions in This Implementation

1. **Reasonable search time**: 2-5 seconds
2. **Material evaluation**: Guides simulation endpoints
3. **Legal move generation**: Full chess rules
4. **Tree reuse**: Maintain search across moves

### Typical Performance

With 2 seconds thinking time:

- ~2000-4000 iterations
- ~1000-2000 nodes in tree
- Depth ~5-10 moves (principal variation)

## Mathematical Foundation

### UCB1 Theorem

UCB1 achieves logarithmic regret bound:

$$R_n \leq 8 \sum_{i: \mu_i < \mu^*} \frac{\ln n}{\Delta_i} + \left(1 + \frac{\pi^2}{3}\right)\left(\sum_{i=1}^K \Delta_i\right)$$

Where $R_n$ is total regret after $n$ rounds.

### Hoeffding's Inequality

Probability bounds on win rate estimates:

$$P(|\bar{X} - \mu| \geq t) \leq 2e^{-2nt^2}$$

Confidence in estimates grows with $\sqrt{n}$.

## Implementation Details

### Node Statistics

```python
class MCTSNode:
    visits: int        # Number of times visited
    wins: float        # Sum of results (0.5 for draws)
    draws: float       # Number of draws
    win_rate: float    # (wins + 0.5*draws) / visits
```

### Result Perspective

Results are always from the perspective of the player who just moved:

- Win for that player: 1.0
- Draw: 0.5
- Loss for that player: 0.0

When backpropagating, flip result for opponent.

### Terminal Nodes

Terminal nodes (checkmate, stalemate, draws) have no children and return immediate results.

## Pseudo-Code

```
function MCTS(root_state, time_limit):
    root = create_node(root_state)

    while time_remaining(time_limit):
        node = root
        state = root_state.copy()

        // Selection
        while node.is_fully_expanded() and not node.is_terminal():
            node = select_child(node, UCB1)
            state.apply_move(node.move)

        // Expansion
        if not node.is_terminal():
            node = expand(node, state)
            state.apply_move(node.move)

        // Simulation
        result = simulate(state)

        // Backpropagation
        while node is not None:
            node.visits += 1
            node.wins += result
            result = 1 - result
            node = node.parent

    return best_child(root, max_visits)
```

## Further Reading

- Browne et al. (2012): "A Survey of Monte Carlo Tree Search Methods"
- Coulom (2006): "Efficient Selectivity and Backup Operators in Monte-Carlo Tree Search"
- Kocsis & Szepesvári (2006): "Bandit based Monte-Carlo Planning"
- Silver et al. (2016): "Mastering the game of Go with deep neural networks and tree search"
