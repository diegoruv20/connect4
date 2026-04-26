"""Connect Four — Main entry point.

Launches the Tkinter GUI by default.
Use --cli for the terminal version, or --train to train the Q-Learning AI.
"""

import argparse
import sys

from board import Board, PLAYER1, PLAYER2
from ai import AI_REGISTRY, get_ais_sorted

# Import all AI modules to trigger registration
import ai.random_ai
import ai.greedy
import ai.alphabeta
import ai.iterative
import ai.mcts
import ai.qlearning


# ── Terminal / CLI mode ────────────────────────────────────────

def _cli_mode():
    from display import render, clear_screen, BOLD, RESET, RED, YELLOW, BLUE

    def get_human_move(board):
        valid = board.get_valid_columns()
        while True:
            try:
                raw = input("  Pick a column (1-7): ").strip()
                col = int(raw) - 1
                if col in valid:
                    return col
                print(f"  Column {raw} is full or invalid. Try again.")
            except (ValueError, EOFError):
                print("  Enter a number between 1 and 7.")

    def pick_ai():
        sorted_ais = get_ais_sorted()
        print(f"\n  {BOLD}Select AI Difficulty:{RESET}\n")
        for i, cls in enumerate(sorted_ais, 1):
            print(f"    {i}. {cls.ai_difficulty_label}  {cls.ai_description}")
        print()
        while True:
            try:
                raw = input("  Choice: ").strip()
                idx = int(raw) - 1
                if 0 <= idx < len(sorted_ais):
                    return sorted_ais[idx].ai_name
                print(f"  Enter a number between 1 and {len(sorted_ais)}.")
            except (ValueError, EOFError):
                print(f"  Enter a number between 1 and {len(sorted_ais)}.")

    def play_game(mode, ai_name=None):
        board = Board()
        current = PLAYER1
        if mode == "pvp":
            names = {PLAYER1: "Player 1", PLAYER2: "Player 2"}
            is_ai = {PLAYER1: False, PLAYER2: False}
            ai_agent = None
        else:
            ai_cls = AI_REGISTRY[ai_name]
            ai_agent = ai_cls(PLAYER2)
            ai_desc = ai_cls.ai_description
            names = {PLAYER1: "You", PLAYER2: f"AI ({ai_desc})"}
            is_ai = {PLAYER1: False, PLAYER2: True}

        while True:
            render(board, names=names, current_player=current)
            if is_ai[current] and ai_agent:
                print("  AI is thinking...")
                col = ai_agent.choose_column(board)
                print(f"  AI chose column {col + 1}")
                import time; time.sleep(0.5)
            else:
                col = get_human_move(board)
            board.drop_piece(col, current)
            if board.is_winner(current):
                render(board, names=names)
                color = RED if current == PLAYER1 else YELLOW
                print(f"  {color}{BOLD}🎉 {names[current]} wins!{RESET}\n")
                return
            if board.is_draw():
                render(board, names=names)
                print(f"  {BLUE}{BOLD}It's a draw!{RESET}\n")
                return
            current = PLAYER2 if current == PLAYER1 else PLAYER1

    while True:
        clear_screen()
        print(f"""
  {BOLD}╔═══════════════════════════════╗
  ║      C O N N E C T   4       ║
  ╠═══════════════════════════════╣
  ║  1. Player vs Player          ║
  ║  2. Player vs AI              ║
  ║  3. Train Q-Learning AI       ║
  ║  4. Quit                      ║
  ╚═══════════════════════════════╝{RESET}
""")
        choice = input("  Choose an option: ").strip()
        if choice == "1":
            play_game("pvp")
            input("  Press Enter to continue...")
        elif choice == "2":
            ai_name = pick_ai()
            play_game("pvai", ai_name)
            input("  Press Enter to continue...")
        elif choice == "3":
            print()
            try:
                raw = input("  Number of training episodes [50000]: ").strip()
                episodes = int(raw) if raw else 50000
            except ValueError:
                episodes = 50000
            print(f"\n  Training Q-Learning agent for {episodes} episodes...\n")
            ai.qlearning.train(episodes=episodes)
            input("\n  Press Enter to continue...")
        elif choice == "4":
            print("\n  Goodbye!\n")
            sys.exit(0)


# ── Entry point ────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Connect Four")
    parser.add_argument("--train", type=int, nargs="?", const=50000, default=None,
                        help="Train Q-Learning AI for N episodes (default: 50000) and exit")
    parser.add_argument("--cli", action="store_true",
                        help="Run in terminal mode instead of the GUI")
    args = parser.parse_args()

    if args.train is not None:
        print(f"\n  Training Q-Learning agent for {args.train} episodes...\n")
        ai.qlearning.train(episodes=args.train)
        return

    if args.cli:
        _cli_mode()
    else:
        from gui import main as gui_main
        gui_main()


if __name__ == "__main__":
    main()
