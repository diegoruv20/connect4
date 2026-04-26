# 🔴🟡 Connect Four

A Connect Four game built in Python with a Tkinter GUI. Play against a friend locally or challenge one of 6 AI opponents ranked by difficulty.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![No Dependencies](https://img.shields.io/badge/Dependencies-None-brightgreen)

## Features

- **Graphical Interface** — Clean Tkinter GUI with animated piece drops and hover previews
- **Player vs Player** — Local two-player mode
- **Player vs AI** — 6 AI algorithms ranked as difficulty levels
- **Q-Learning Training** — Train the RL agent from the GUI or command line
- **Terminal Mode** — Optional CLI mode with ANSI-colored board (`--cli`)
- **Zero Dependencies** — Uses only Python standard library

## AI Difficulty Levels

| Difficulty | Algorithm | Description |
|---|---|---|
| 🟢 Easy | **Random** | Picks any open column at random |
| 🟡 Medium | **Greedy** | Evaluates each immediate move and picks the best |
| 🟠 Hard | **Q-Learning (RL)** | Reinforcement learning agent trained via self-play |
| 🔴 Expert | **Alpha-Beta Pruning** | Deep game-tree search with pruning (depth 6) |
| 🟣 Master | **MCTS** | Monte Carlo Tree Search — simulates thousands of games |
| 💀 Grandmaster | **Iterative Deepening** | Searches as deep as possible within a 2-second time budget |

## Quick Start

```bash
# Clone the repository
git clone https://github.com/diegoruv20/connect4.git
cd connect4

# Launch the GUI (default)
python main.py

# Or use terminal mode
python main.py --cli
```

**Requirements:** Python 3.10+ (no pip packages needed)

## Usage

### GUI Mode (default)

```bash
python main.py
```

The main menu lets you:
1. **Player vs Player** — Take turns clicking columns
2. **Player vs AI** — Select a difficulty level, then play
3. **Train Q-Learning AI** — Run self-play training episodes to improve the RL agent

### Terminal Mode

```bash
python main.py --cli
```

### Train Q-Learning AI

From the command line (runs training and exits):

```bash
python main.py --train          # Default: 50,000 episodes
python main.py --train 200000   # Custom episode count
```

Or use the "Train Q-Learning AI" option in the GUI/CLI menus.

The trained model is saved to `qtable.json` and automatically loaded when you play against the Q-Learning AI.

## Project Structure

```
connect4/
├── main.py              # Entry point — launches GUI or CLI
├── gui.py               # Tkinter graphical interface
├── board.py             # Board state, move validation, win detection
├── display.py           # Terminal renderer (ANSI colors)
├── heuristic.py         # Shared board evaluation function
├── qtable.json          # Pre-trained Q-Learning model (generated via --train)
├── ai/
│   ├── __init__.py      # AI base class, registry, difficulty system
│   ├── random_ai.py     # 🟢 Easy — Random
│   ├── greedy.py        # 🟡 Medium — Greedy
│   ├── qlearning.py     # 🟠 Hard — Q-Learning (RL)
│   ├── alphabeta.py     # 🔴 Expert — Alpha-Beta Pruning
│   ├── mcts.py          # 🟣 Master — MCTS
│   └── iterative.py     # 💀 Grandmaster — Iterative Deepening
└── README.md
```

## Architecture

### Board (`board.py`)

The `Board` class manages a 6×7 grid with methods for:
- `drop_piece(col, piece)` — Drop a piece with gravity
- `is_winner(piece)` — Check all four directions for four-in-a-row
- `is_draw()` / `is_terminal()` — Game-over detection
- `get_valid_columns()` — Available columns
- `clone()` — Deep copy for AI search trees

### Heuristic (`heuristic.py`)

A shared evaluation function used by Greedy, Alpha-Beta, Iterative Deepening, and Q-Learning:
- Scans every window of 4 cells (horizontal, vertical, both diagonals)
- Scores patterns: 4-in-a-row (100), 3+empty (5), 2+2empty (2), opponent 3+empty (-4)
- Adds a center-column bonus for positional advantage

### AI System (`ai/`)

All AIs extend `BaseAI` and implement `choose_column(board) → int`. A decorator-based registry with difficulty metadata enables automatic sorting and display:

```python
@register("myai", "Description", difficulty="expert")
class MyAI(BaseAI):
    def choose_column(self, board):
        ...
```

### Algorithm Details

- **Random** — `random.choice(valid_columns)`
- **Greedy** — One-move lookahead using the heuristic
- **Q-Learning** — Feature-based tabular RL; extracts compact features (threat counts, center control) to keep the state space tractable; trains via self-play with epsilon-greedy exploration and decaying ε
- **Alpha-Beta** — Minimax with alpha-beta pruning, depth 6
- **MCTS** — Upper Confidence Bound (UCB1) tree policy, random rollout simulation, 2-second time budget
- **Iterative Deepening** — Alpha-beta search repeated at increasing depths within a 2-second time limit; always has a best move ready when time expires

## License

MIT
