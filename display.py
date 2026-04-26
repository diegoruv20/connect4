"""Connect Four — Terminal display."""

import os
from board import ROWS, COLS, EMPTY, PLAYER1, PLAYER2

# ANSI colors
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
BOLD = "\033[1m"
RESET = "\033[0m"

PIECE_MAP = {
    EMPTY:   "·",
    PLAYER1: f"{RED}●{RESET}",
    PLAYER2: f"{YELLOW}●{RESET}",
}


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def render(board, names=None, current_player=None, message=None):
    """Print the board to the terminal."""
    if names is None:
        names = {PLAYER1: "Player 1", PLAYER2: "Player 2"}

    clear_screen()
    print()
    print(f"  {BOLD}C O N N E C T   F O U R{RESET}")
    print()

    # Column headers
    header = "  ".join(f"{BOLD}{c + 1}{RESET}" for c in range(COLS))
    print(f"  {header}")
    print(f"  {'─' * (COLS * 3 - 1)}")

    for r in range(ROWS):
        row_str = "  ".join(f" {PIECE_MAP[board.grid[r][c]]}" for c in range(COLS))
        print(f" {row_str}")

    print(f"  {'─' * (COLS * 3 - 1)}")
    print()

    # Player legend
    p1_label = names[PLAYER1]
    p2_label = names[PLAYER2]
    print(f"  {PIECE_MAP[PLAYER1]} {p1_label}    {PIECE_MAP[PLAYER2]} {p2_label}")

    if current_player is not None:
        color = RED if current_player == PLAYER1 else YELLOW
        print(f"\n  {color}{BOLD}{names[current_player]}'s turn{RESET}")

    if message:
        print(f"\n  {BLUE}{message}{RESET}")
    print()
