"""Connect Four — Tkinter GUI."""

import sys
import os
import threading
import tkinter as tk
from tkinter import messagebox

from board import Board, ROWS, COLS, EMPTY, PLAYER1, PLAYER2
from ai import AI_REGISTRY, get_ais_sorted

# Import all AI modules to trigger registration
import ai.random_ai
import ai.greedy
import ai.alphabeta
import ai.iterative
import ai.mcts
import ai.qlearning

# --- Colors ---
BG = "#2C3E50"
BOARD_COLOR = "#2980B9"
EMPTY_COLOR = "#1A252F"
P1_COLOR = "#E74C3C"
P2_COLOR = "#F1C40F"
HOVER_P1 = "#FF6B6B"
HOVER_P2 = "#FFE066"
TEXT_COLOR = "#ECF0F1"
ACCENT = "#3498DB"

CELL_SIZE = 80
PIECE_PAD = 8
ANIM_SPEED = 40  # ms per row during drop animation

COLORS = {PLAYER1: P1_COLOR, PLAYER2: P2_COLOR, EMPTY: EMPTY_COLOR}


class ConnectFourApp:
    WIDTH = COLS * CELL_SIZE + 60   # fixed window width
    HEIGHT = 700                     # fixed window height

    def __init__(self, root):
        self.root = root
        self.root.title("Connect Four")
        self.root.configure(bg=BG)
        self.root.geometry(f"{self.WIDTH}x{self.HEIGHT}")
        self.root.resizable(False, False)

        self.board = Board()
        self.current_player = PLAYER1
        self.game_active = False
        self.ai_agent = None
        self.ai_thinking = False
        self.mode = None  # "pvp" or "pvai"
        self.names = {PLAYER1: "Player 1", PLAYER2: "Player 2"}
        self.hover_col = -1

        self._build_menu_screen()

    # ─── Menu Screen ───────────────────────────────────────────

    def _build_menu_screen(self):
        self._clear()
        self.game_active = False

        frame = tk.Frame(self.root, bg=BG)
        frame.pack(expand=True, fill="both", padx=40, pady=30)

        tk.Label(frame, text="C O N N E C T  4", font=("Segoe UI", 32, "bold"),
                 fg=P1_COLOR, bg=BG).pack(pady=(20, 30))

        btn_style = dict(font=("Segoe UI", 16), width=25, bd=0, cursor="hand2",
                         activebackground=ACCENT, activeforeground="white")

        tk.Button(frame, text="👫  Player vs Player", bg=BOARD_COLOR, fg=TEXT_COLOR,
                  command=self._start_pvp, **btn_style).pack(pady=8)
        tk.Button(frame, text="🤖  Player vs AI", bg=BOARD_COLOR, fg=TEXT_COLOR,
                  command=self._show_ai_picker, **btn_style).pack(pady=8)
        tk.Button(frame, text="🧠  Train Q-Learning AI", bg=BOARD_COLOR, fg=TEXT_COLOR,
                  command=self._show_train_dialog, **btn_style).pack(pady=8)
        tk.Button(frame, text="❌  Quit", bg="#7F8C8D", fg=TEXT_COLOR,
                  command=self.root.quit, **btn_style).pack(pady=(20, 0))

    # ─── AI Picker ─────────────────────────────────────────────

    def _show_ai_picker(self):
        self._clear()

        frame = tk.Frame(self.root, bg=BG)
        frame.pack(expand=True, fill="both", padx=40, pady=20)

        tk.Label(frame, text="Select Difficulty", font=("Segoe UI", 24, "bold"),
                 fg=TEXT_COLOR, bg=BG).pack(pady=(10, 20))

        for cls in get_ais_sorted():
            btn = tk.Button(
                frame,
                text=f"  {cls.ai_difficulty_label}  —  {cls.ai_description}",
                font=("Segoe UI", 13), anchor="w",
                width=42, bg=BOARD_COLOR, fg=TEXT_COLOR, bd=0, cursor="hand2",
                activebackground=ACCENT, activeforeground="white",
                command=lambda n=cls.ai_name: self._start_pvai(n),
            )
            btn.pack(pady=4)

        tk.Button(frame, text="← Back", font=("Segoe UI", 12), bg="#7F8C8D",
                  fg=TEXT_COLOR, bd=0, cursor="hand2",
                  command=self._build_menu_screen).pack(pady=(15, 0))

    # ─── Training Dialog ───────────────────────────────────────

    def _show_train_dialog(self):
        self._clear()
        frame = tk.Frame(self.root, bg=BG)
        frame.pack(expand=True, fill="both", padx=40, pady=30)

        tk.Label(frame, text="Train Q-Learning AI", font=("Segoe UI", 24, "bold"),
                 fg=TEXT_COLOR, bg=BG).pack(pady=(10, 20))

        tk.Label(frame, text="Number of episodes:", font=("Segoe UI", 14),
                 fg=TEXT_COLOR, bg=BG).pack()
        entry = tk.Entry(frame, font=("Segoe UI", 14), width=15, justify="center")
        entry.insert(0, "50000")
        entry.pack(pady=5)

        self._train_status = tk.Label(frame, text="", font=("Segoe UI", 12),
                                       fg=P2_COLOR, bg=BG)
        self._train_status.pack(pady=10)

        self._train_btn = tk.Button(
            frame, text="Start Training", font=("Segoe UI", 14), bg=ACCENT,
            fg="white", bd=0, cursor="hand2",
            command=lambda: self._run_training(entry.get()),
        )
        self._train_btn.pack(pady=5)

        tk.Button(frame, text="← Back", font=("Segoe UI", 12), bg="#7F8C8D",
                  fg=TEXT_COLOR, bd=0, cursor="hand2",
                  command=self._build_menu_screen).pack(pady=(15, 0))

    def _run_training(self, episodes_str):
        try:
            episodes = int(episodes_str)
        except ValueError:
            episodes = 50000
        self._train_btn.config(state="disabled", text="Training...")
        self._train_status.config(text=f"Training for {episodes} episodes...")

        def do_train():
            ai.qlearning.train(episodes=episodes, verbose=False)
            self.root.after(0, lambda: self._train_status.config(
                text=f"✅ Training complete! ({episodes} episodes)"))
            self.root.after(0, lambda: self._train_btn.config(
                state="normal", text="Start Training"))

        threading.Thread(target=do_train, daemon=True).start()

    # ─── Start Game ────────────────────────────────────────────

    def _start_pvp(self):
        self.mode = "pvp"
        self.ai_agent = None
        self.names = {PLAYER1: "Player 1 (Red)", PLAYER2: "Player 2 (Yellow)"}
        self._start_game()

    def _start_pvai(self, ai_name):
        self.mode = "pvai"
        cls = AI_REGISTRY[ai_name]
        self.ai_agent = cls(PLAYER2)
        self.names = {PLAYER1: "You (Red)", PLAYER2: f"AI {cls.ai_difficulty_label}"}
        self._start_game()

    def _start_game(self):
        self.board = Board()
        self.current_player = PLAYER1
        self.game_active = True
        self.ai_thinking = False
        self._build_game_screen()

    # ─── Game Screen ───────────────────────────────────────────

    def _build_game_screen(self):
        self._clear()

        top = tk.Frame(self.root, bg=BG)
        top.pack(fill="x", padx=20, pady=(10, 0))

        self.status_label = tk.Label(top, text="", font=("Segoe UI", 16, "bold"),
                                      fg=TEXT_COLOR, bg=BG)
        self.status_label.pack(side="left", padx=10)

        tk.Button(top, text="Menu", font=("Segoe UI", 11), bg="#7F8C8D",
                  fg=TEXT_COLOR, bd=0, cursor="hand2",
                  command=self._build_menu_screen).pack(side="right", padx=5)
        tk.Button(top, text="Restart", font=("Segoe UI", 11), bg=ACCENT,
                  fg="white", bd=0, cursor="hand2",
                  command=self._restart_game).pack(side="right", padx=5)

        canvas_w = COLS * CELL_SIZE + 20
        canvas_h = ROWS * CELL_SIZE + 20

        self.canvas = tk.Canvas(self.root, width=canvas_w, height=canvas_h,
                                bg=BOARD_COLOR, highlightthickness=0)
        self.canvas.pack(padx=20, pady=10)

        # Column number labels
        nums = tk.Frame(self.root, bg=BG)
        nums.pack()
        for c in range(COLS):
            x = 10 + c * CELL_SIZE + CELL_SIZE // 2
            tk.Label(nums, text=str(c + 1), font=("Segoe UI", 12, "bold"),
                     fg=TEXT_COLOR, bg=BG, width=3).pack(side="left", padx=(CELL_SIZE // 4, CELL_SIZE // 4))

        # Legend
        legend = tk.Frame(self.root, bg=BG)
        legend.pack(pady=(5, 15))
        tk.Label(legend, text="●", font=("Segoe UI", 18), fg=P1_COLOR, bg=BG).pack(side="left")
        tk.Label(legend, text=f" {self.names[PLAYER1]}  ", font=("Segoe UI", 12),
                 fg=TEXT_COLOR, bg=BG).pack(side="left")
        tk.Label(legend, text="●", font=("Segoe UI", 18), fg=P2_COLOR, bg=BG).pack(side="left")
        tk.Label(legend, text=f" {self.names[PLAYER2]}", font=("Segoe UI", 12),
                 fg=TEXT_COLOR, bg=BG).pack(side="left")

        self.canvas.bind("<Motion>", self._on_hover)
        self.canvas.bind("<Leave>", self._on_leave)
        self.canvas.bind("<Button-1>", self._on_click)

        self._draw_board()
        self._update_status()

    def _restart_game(self):
        ai_name = None
        if self.ai_agent:
            # Find the AI name from registry
            for name, cls in AI_REGISTRY.items():
                if isinstance(self.ai_agent, cls):
                    ai_name = name
                    break
        if self.mode == "pvp":
            self._start_pvp()
        elif ai_name:
            self._start_pvai(ai_name)

    # ─── Drawing ───────────────────────────────────────────────

    def _draw_board(self):
        self.canvas.delete("all")
        for r in range(ROWS):
            for c in range(COLS):
                x1 = 10 + c * CELL_SIZE + PIECE_PAD
                y1 = 10 + r * CELL_SIZE + PIECE_PAD
                x2 = 10 + (c + 1) * CELL_SIZE - PIECE_PAD
                y2 = 10 + (r + 1) * CELL_SIZE - PIECE_PAD
                color = COLORS[self.board.grid[r][c]]
                self.canvas.create_oval(x1, y1, x2, y2, fill=color, outline="")

        # Hover preview
        if self.hover_col >= 0 and self.game_active and not self.ai_thinking:
            c = self.hover_col
            if c in self.board.get_valid_columns():
                hover_color = HOVER_P1 if self.current_player == PLAYER1 else HOVER_P2
                x1 = 10 + c * CELL_SIZE + PIECE_PAD
                y1 = 10 + 0 * CELL_SIZE + PIECE_PAD  # top row preview
                x2 = 10 + (c + 1) * CELL_SIZE - PIECE_PAD
                y2 = 10 + 0 * CELL_SIZE + CELL_SIZE - PIECE_PAD
                # Find landing row and show ghost
                for r in range(ROWS - 1, -1, -1):
                    if self.board.grid[r][c] == EMPTY:
                        gy1 = 10 + r * CELL_SIZE + PIECE_PAD
                        gy2 = 10 + (r + 1) * CELL_SIZE - PIECE_PAD
                        self.canvas.create_oval(
                            x1, gy1, x2, gy2, fill="", outline=hover_color, width=3, dash=(4, 4))
                        break

    def _update_status(self):
        if not self.game_active:
            return
        color = P1_COLOR if self.current_player == PLAYER1 else P2_COLOR
        name = self.names[self.current_player]
        if self.ai_thinking:
            self.status_label.config(text=f"🤔 {name} is thinking...", fg=color)
        else:
            self.status_label.config(text=f"🔴 {name}'s turn" if self.current_player == PLAYER1
                                     else f"🟡 {name}'s turn", fg=color)

    # ─── Interaction ───────────────────────────────────────────

    def _on_hover(self, event):
        col = (event.x - 10) // CELL_SIZE
        if 0 <= col < COLS:
            self.hover_col = col
        else:
            self.hover_col = -1
        if self.game_active:
            self._draw_board()

    def _on_leave(self, _event):
        self.hover_col = -1
        if self.game_active:
            self._draw_board()

    def _on_click(self, event):
        if not self.game_active or self.ai_thinking:
            return
        col = (event.x - 10) // CELL_SIZE
        if col < 0 or col >= COLS or col not in self.board.get_valid_columns():
            return
        self._do_move(col)

    def _do_move(self, col):
        """Execute a move with drop animation, then check win/draw."""
        # Find landing row
        landing_row = -1
        for r in range(ROWS - 1, -1, -1):
            if self.board.grid[r][col] == EMPTY:
                landing_row = r
                break
        if landing_row < 0:
            return

        # Animate drop
        self._animate_drop(col, landing_row, self.current_player, 0)

    def _animate_drop(self, col, landing_row, piece, current_row):
        """Animate piece falling row by row."""
        if current_row > 0:
            # Clear previous position
            pr = current_row - 1
            x1 = 10 + col * CELL_SIZE + PIECE_PAD
            y1 = 10 + pr * CELL_SIZE + PIECE_PAD
            x2 = 10 + (col + 1) * CELL_SIZE - PIECE_PAD
            y2 = 10 + (pr + 1) * CELL_SIZE - PIECE_PAD
            self.canvas.create_oval(x1, y1, x2, y2, fill=EMPTY_COLOR, outline="")

        if current_row <= landing_row:
            # Draw at current position
            color = COLORS[piece]
            x1 = 10 + col * CELL_SIZE + PIECE_PAD
            y1 = 10 + current_row * CELL_SIZE + PIECE_PAD
            x2 = 10 + (col + 1) * CELL_SIZE - PIECE_PAD
            y2 = 10 + (current_row + 1) * CELL_SIZE - PIECE_PAD
            self.canvas.create_oval(x1, y1, x2, y2, fill=color, outline="")
            self.root.after(ANIM_SPEED, self._animate_drop, col, landing_row, piece, current_row + 1)
        else:
            # Animation complete — commit the move
            self.board.drop_piece(col, piece)
            self._draw_board()
            self._after_move()

    def _after_move(self):
        if self.board.is_winner(self.current_player):
            color = P1_COLOR if self.current_player == PLAYER1 else P2_COLOR
            self.status_label.config(
                text=f"🎉 {self.names[self.current_player]} wins!", fg=color)
            self.game_active = False
            return

        if self.board.is_draw():
            self.status_label.config(text="🤝 It's a draw!", fg=TEXT_COLOR)
            self.game_active = False
            return

        # Switch turn
        self.current_player = PLAYER2 if self.current_player == PLAYER1 else PLAYER1
        self._update_status()

        # If AI's turn, trigger AI move
        if self.mode == "pvai" and self.current_player == PLAYER2 and self.ai_agent:
            self.ai_thinking = True
            self._update_status()
            threading.Thread(target=self._ai_move, daemon=True).start()

    def _ai_move(self):
        col = self.ai_agent.choose_column(self.board)
        self.root.after(0, self._ai_move_done, col)

    def _ai_move_done(self, col):
        self.ai_thinking = False
        if self.game_active:
            self._do_move(col)

    # ─── Utils ─────────────────────────────────────────────────

    def _clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()


def main():
    root = tk.Tk()
    root.geometry("")  # auto-size
    app = ConnectFourApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
