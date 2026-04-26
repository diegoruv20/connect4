"""Connect Four — Tkinter GUI."""

import threading
import tkinter as tk

from board import Board, ROWS, COLS, EMPTY, PLAYER1, PLAYER2
from ai import AI_REGISTRY, get_ais_sorted

# Import all AI modules to trigger registration
import ai.random_ai
import ai.greedy
import ai.alphabeta
import ai.iterative
import ai.mcts
import ai.qlearning

# ── Theme ──────────────────────────────────────────────────────
BG = "#1B2838"
BG_LIGHT = "#2A3A4E"
BOARD_COLOR = "#1565C0"
BOARD_BORDER = "#0D47A1"
EMPTY_COLOR = "#0E1B2A"
P1_COLOR = "#EF4444"
P1_GLOW = "#FCA5A5"
P2_COLOR = "#FACC15"
P2_GLOW = "#FDE68A"
HOVER_P1 = "#F87171"
HOVER_P2 = "#FDE047"
TEXT_COLOR = "#E2E8F0"
TEXT_DIM = "#94A3B8"
ACCENT = "#3B82F6"
ACCENT_HOVER = "#60A5FA"
SUCCESS = "#22C55E"
BTN_BG = "#334155"
BTN_HOVER = "#475569"

CELL_SIZE = 82
PIECE_RADIUS = 30
ANIM_SPEED = 35  # ms per row during drop animation

COLORS = {PLAYER1: P1_COLOR, PLAYER2: P2_COLOR, EMPTY: EMPTY_COLOR}
GLOW = {PLAYER1: P1_GLOW, PLAYER2: P2_GLOW}

WIN_WIDTH = 640
WIN_HEIGHT = 740


class ConnectFourApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Connect Four")
        self.root.configure(bg=BG)
        self.root.geometry(f"{WIN_WIDTH}x{WIN_HEIGHT}")
        self.root.minsize(WIN_WIDTH, WIN_HEIGHT)
        self.root.maxsize(WIN_WIDTH, WIN_HEIGHT)
        self.root.resizable(False, False)

        self.board = Board()
        self.current_player = PLAYER1
        self.game_active = False
        self.ai_agent = None
        self.ai_thinking = False
        self.animating = False
        self.mode = None
        self.names = {PLAYER1: "Player 1", PLAYER2: "Player 2"}
        self.hover_col = -1
        self.move_count = 0
        self._ai_name = None

        self._build_menu_screen()

    # ─── Styled Button Helper ──────────────────────────────────

    def _make_button(self, parent, text, command, bg=BTN_BG, fg=TEXT_COLOR,
                     font_size=14, width=30, pady=6):
        btn = tk.Button(
            parent, text=text, command=command,
            font=("Segoe UI", font_size), fg=fg, bg=bg,
            activebackground=BTN_HOVER, activeforeground="white",
            bd=0, cursor="hand2", width=width, pady=pady,
            relief="flat",
        )
        btn.bind("<Enter>", lambda e: btn.config(bg=BTN_HOVER))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg))
        return btn

    # ─── Menu Screen ───────────────────────────────────────────

    def _build_menu_screen(self):
        self._clear()
        self.game_active = False

        frame = tk.Frame(self.root, bg=BG)
        frame.pack(expand=True)

        # Title with colored letters
        title_frame = tk.Frame(frame, bg=BG)
        title_frame.pack(pady=(30, 10))
        for i, ch in enumerate("CONNECT"):
            color = P1_COLOR if i % 2 == 0 else P2_COLOR
            tk.Label(title_frame, text=ch, font=("Segoe UI", 38, "bold"),
                     fg=color, bg=BG).pack(side="left")
        tk.Label(title_frame, text="  4", font=("Segoe UI", 38, "bold"),
                 fg=ACCENT, bg=BG).pack(side="left")

        # Subtitle
        tk.Label(frame, text="Drop your pieces, connect four to win!",
                 font=("Segoe UI", 11), fg=TEXT_DIM, bg=BG).pack(pady=(0, 30))

        # Menu buttons
        self._make_button(frame, "👫  Player vs Player", self._start_pvp,
                          bg=BOARD_COLOR).pack(pady=6)
        self._make_button(frame, "🤖  Player vs AI", self._show_ai_picker,
                          bg=BOARD_COLOR).pack(pady=6)
        self._make_button(frame, "🧠  Train Q-Learning", self._show_train_dialog,
                          bg=BG_LIGHT).pack(pady=6)
        self._make_button(frame, "❌  Quit", self.root.quit,
                          bg="#7F1D1D", font_size=12, width=15).pack(pady=(20, 0))

    # ─── AI Picker ─────────────────────────────────────────────

    def _show_ai_picker(self):
        self._clear()

        frame = tk.Frame(self.root, bg=BG)
        frame.pack(expand=True)

        tk.Label(frame, text="Select Difficulty", font=("Segoe UI", 26, "bold"),
                 fg=TEXT_COLOR, bg=BG).pack(pady=(20, 5))
        tk.Label(frame, text="Choose your opponent's strength",
                 font=("Segoe UI", 11), fg=TEXT_DIM, bg=BG).pack(pady=(0, 20))

        # Difficulty colors for button backgrounds
        diff_colors = {
            "easy": "#166534", "medium": "#854D0E", "hard": "#9A3412",
            "expert": "#991B1B", "master": "#581C87", "grandmaster": "#1E1B4B",
        }

        for cls in get_ais_sorted():
            bg = diff_colors.get(cls.ai_difficulty, BTN_BG)
            btn = self._make_button(
                frame,
                f"{cls.ai_difficulty_label}  —  {cls.ai_description}",
                lambda n=cls.ai_name: self._start_pvai(n),
                bg=bg, font_size=12, width=42,
            )
            btn.pack(pady=4)

        self._make_button(frame, "← Back to Menu", self._build_menu_screen,
                          bg=BG_LIGHT, font_size=11, width=20).pack(pady=(20, 0))

    # ─── Training Dialog ───────────────────────────────────────

    def _show_train_dialog(self):
        self._clear()
        frame = tk.Frame(self.root, bg=BG)
        frame.pack(expand=True)

        tk.Label(frame, text="🧠 Train Q-Learning AI", font=("Segoe UI", 24, "bold"),
                 fg=TEXT_COLOR, bg=BG).pack(pady=(20, 5))
        tk.Label(frame, text="Improve the RL agent through self-play",
                 font=("Segoe UI", 11), fg=TEXT_DIM, bg=BG).pack(pady=(0, 25))

        tk.Label(frame, text="Training Episodes:", font=("Segoe UI", 13),
                 fg=TEXT_COLOR, bg=BG).pack()
        entry = tk.Entry(frame, font=("Segoe UI", 14), width=12, justify="center",
                         bg=BG_LIGHT, fg=TEXT_COLOR, insertbackground=TEXT_COLOR,
                         bd=0, relief="flat")
        entry.insert(0, "50000")
        entry.pack(pady=8, ipady=4)

        self._train_progress = tk.Label(frame, text="", font=("Segoe UI", 11),
                                         fg=TEXT_DIM, bg=BG)
        self._train_progress.pack(pady=5)

        self._train_status = tk.Label(frame, text="", font=("Segoe UI", 13, "bold"),
                                       fg=P2_COLOR, bg=BG)
        self._train_status.pack(pady=5)

        self._train_btn = self._make_button(
            frame, "▶  Start Training",
            lambda: self._run_training(entry.get()),
            bg=ACCENT, font_size=13, width=20,
        )
        self._train_btn.pack(pady=10)

        self._make_button(frame, "← Back to Menu", self._build_menu_screen,
                          bg=BG_LIGHT, font_size=11, width=20).pack(pady=(10, 0))

    def _run_training(self, episodes_str):
        try:
            episodes = int(episodes_str)
        except ValueError:
            episodes = 50000
        self._train_btn.config(state="disabled", text="⏳ Training...")
        self._train_status.config(text="")
        self._train_progress.config(text=f"0 / {episodes:,} episodes")

        def do_train():
            def on_progress(ep, total):
                self.root.after(0, lambda: self._train_progress.config(
                    text=f"{ep:,} / {total:,} episodes"))

            ai.qlearning.train(episodes=episodes, verbose=False,
                               progress_callback=on_progress)
            self.root.after(0, lambda: self._train_status.config(
                text=f"✅ Training complete!", fg=SUCCESS))
            self.root.after(0, lambda: self._train_progress.config(
                text=f"{episodes:,} / {episodes:,} episodes"))
            self.root.after(0, lambda: self._train_btn.config(
                state="normal", text="▶  Start Training"))

        threading.Thread(target=do_train, daemon=True).start()

    # ─── Start Game ────────────────────────────────────────────

    def _start_pvp(self):
        self.mode = "pvp"
        self.ai_agent = None
        self._ai_name = None
        self.names = {PLAYER1: "Player 1", PLAYER2: "Player 2"}
        self._start_game()

    def _start_pvai(self, ai_name):
        self.mode = "pvai"
        self._ai_name = ai_name
        cls = AI_REGISTRY[ai_name]
        self.ai_agent = cls(PLAYER2)
        self.names = {PLAYER1: "You", PLAYER2: f"AI {cls.ai_difficulty_label}"}
        self._start_game()

    def _start_game(self):
        self.board = Board()
        self.current_player = PLAYER1
        self.game_active = True
        self.ai_thinking = False
        self.animating = False
        self.move_count = 0
        self._build_game_screen()

    # ─── Game Screen ───────────────────────────────────────────

    def _build_game_screen(self):
        self._clear()

        # Top bar
        top = tk.Frame(self.root, bg=BG)
        top.pack(fill="x", padx=15, pady=(10, 0))

        self.status_label = tk.Label(top, text="", font=("Segoe UI", 15, "bold"),
                                      fg=TEXT_COLOR, bg=BG, anchor="w", width=30)
        self.status_label.pack(side="left", padx=5)

        btn_frame = tk.Frame(top, bg=BG)
        btn_frame.pack(side="right")

        menu_btn = self._make_button(btn_frame, "Menu", self._confirm_menu,
                                     bg=BG_LIGHT, font_size=10, width=6, pady=3)
        menu_btn.pack(side="right", padx=3)

        restart_btn = self._make_button(btn_frame, "↻ New", self._restart_game,
                                        bg=ACCENT, font_size=10, width=7, pady=3)
        restart_btn.pack(side="right", padx=3)

        # Board canvas
        board_w = COLS * CELL_SIZE + 20
        board_h = ROWS * CELL_SIZE + 20

        canvas_frame = tk.Frame(self.root, bg=BOARD_BORDER, bd=3, relief="flat")
        canvas_frame.pack(padx=20, pady=(10, 5))

        self.canvas = tk.Canvas(canvas_frame, width=board_w, height=board_h,
                                bg=BOARD_COLOR, highlightthickness=0)
        self.canvas.pack()

        # Column indicators (arrow buttons)
        col_frame = tk.Frame(self.root, bg=BG)
        col_frame.pack()
        self._col_labels = []
        for c in range(COLS):
            lbl = tk.Label(col_frame, text="▼", font=("Segoe UI", 14),
                           fg=TEXT_DIM, bg=BG, width=4, cursor="hand2")
            lbl.pack(side="left", padx=(CELL_SIZE // 6, CELL_SIZE // 6))
            lbl.bind("<Button-1>", lambda e, col=c: self._on_col_click(col))
            lbl.bind("<Enter>", lambda e, col=c: self._on_col_enter(col))
            lbl.bind("<Leave>", lambda e: self._on_col_leave())
            self._col_labels.append(lbl)

        # Bottom info bar
        bottom = tk.Frame(self.root, bg=BG)
        bottom.pack(fill="x", padx=20, pady=(8, 10))

        # Player indicators
        p1_frame = tk.Frame(bottom, bg=BG)
        p1_frame.pack(side="left")
        tk.Canvas(p1_frame, width=18, height=18, bg=BG, highlightthickness=0,
                  ).pack(side="left", padx=(0, 5))
        p1_canvas = p1_frame.winfo_children()[0]
        p1_canvas.create_oval(2, 2, 16, 16, fill=P1_COLOR, outline="")
        tk.Label(p1_frame, text=self.names[PLAYER1], font=("Segoe UI", 11, "bold"),
                 fg=P1_COLOR, bg=BG).pack(side="left")

        # Move counter
        self.move_label = tk.Label(bottom, text="Move 0", font=("Segoe UI", 10),
                                    fg=TEXT_DIM, bg=BG)
        self.move_label.pack(side="left", expand=True)

        p2_frame = tk.Frame(bottom, bg=BG)
        p2_frame.pack(side="right")
        tk.Label(p2_frame, text=self.names[PLAYER2], font=("Segoe UI", 11, "bold"),
                 fg=P2_COLOR, bg=BG).pack(side="left")
        p2_canvas = tk.Canvas(p2_frame, width=18, height=18, bg=BG, highlightthickness=0)
        p2_canvas.pack(side="left", padx=(5, 0))
        p2_canvas.create_oval(2, 2, 16, 16, fill=P2_COLOR, outline="")

        self.canvas.bind("<Motion>", self._on_hover)
        self.canvas.bind("<Leave>", self._on_leave)
        self.canvas.bind("<Button-1>", self._on_click)

        self._draw_board()
        self._update_status()

    def _confirm_menu(self):
        if self.game_active and self.move_count > 0:
            if not tk.messagebox.askyesno("Quit Game", "Leave current game?"):
                return
        self._build_menu_screen()

    def _restart_game(self):
        if self.mode == "pvp":
            self._start_pvp()
        elif self._ai_name:
            self._start_pvai(self._ai_name)

    # ─── Drawing ───────────────────────────────────────────────

    def _draw_board(self):
        self.canvas.delete("all")

        # Draw grid of circles
        for r in range(ROWS):
            for c in range(COLS):
                cx = 10 + c * CELL_SIZE + CELL_SIZE // 2
                cy = 10 + r * CELL_SIZE + CELL_SIZE // 2
                piece = self.board.grid[r][c]
                color = COLORS[piece]

                # Subtle shadow for placed pieces
                if piece != EMPTY:
                    self.canvas.create_oval(
                        cx - PIECE_RADIUS + 2, cy - PIECE_RADIUS + 2,
                        cx + PIECE_RADIUS + 2, cy + PIECE_RADIUS + 2,
                        fill="#00000040", outline="")

                self.canvas.create_oval(
                    cx - PIECE_RADIUS, cy - PIECE_RADIUS,
                    cx + PIECE_RADIUS, cy + PIECE_RADIUS,
                    fill=color, outline="")

                # Highlight/shine on placed pieces
                if piece != EMPTY:
                    self.canvas.create_oval(
                        cx - PIECE_RADIUS + 8, cy - PIECE_RADIUS + 6,
                        cx - 4, cy - 4,
                        fill="", outline=GLOW[piece], width=1)

        # Hover ghost piece
        if self.hover_col >= 0 and self.game_active and not self.ai_thinking and not self.animating:
            c = self.hover_col
            if c in self.board.get_valid_columns():
                hover_color = HOVER_P1 if self.current_player == PLAYER1 else HOVER_P2
                for r in range(ROWS - 1, -1, -1):
                    if self.board.grid[r][c] == EMPTY:
                        cx = 10 + c * CELL_SIZE + CELL_SIZE // 2
                        cy = 10 + r * CELL_SIZE + CELL_SIZE // 2
                        self.canvas.create_oval(
                            cx - PIECE_RADIUS, cy - PIECE_RADIUS,
                            cx + PIECE_RADIUS, cy + PIECE_RADIUS,
                            fill="", outline=hover_color, width=3, dash=(6, 4))
                        break

        # Highlight winning pieces
        if not self.game_active:
            winning = self._get_winning_cells()
            if winning:
                for r, c in winning:
                    cx = 10 + c * CELL_SIZE + CELL_SIZE // 2
                    cy = 10 + r * CELL_SIZE + CELL_SIZE // 2
                    self.canvas.create_oval(
                        cx - PIECE_RADIUS - 4, cy - PIECE_RADIUS - 4,
                        cx + PIECE_RADIUS + 4, cy + PIECE_RADIUS + 4,
                        fill="", outline="white", width=3)

    def _get_winning_cells(self):
        """Return the list of (row, col) cells forming the winning four."""
        g = self.board.grid
        for piece in (PLAYER1, PLAYER2):
            # Horizontal
            for r in range(ROWS):
                for c in range(COLS - 3):
                    if g[r][c] == g[r][c+1] == g[r][c+2] == g[r][c+3] == piece:
                        return [(r, c), (r, c+1), (r, c+2), (r, c+3)]
            # Vertical
            for r in range(ROWS - 3):
                for c in range(COLS):
                    if g[r][c] == g[r+1][c] == g[r+2][c] == g[r+3][c] == piece:
                        return [(r, c), (r+1, c), (r+2, c), (r+3, c)]
            # Diagonal ↘
            for r in range(ROWS - 3):
                for c in range(COLS - 3):
                    if g[r][c] == g[r+1][c+1] == g[r+2][c+2] == g[r+3][c+3] == piece:
                        return [(r, c), (r+1, c+1), (r+2, c+2), (r+3, c+3)]
            # Diagonal ↙
            for r in range(3, ROWS):
                for c in range(COLS - 3):
                    if g[r][c] == g[r-1][c+1] == g[r-2][c+2] == g[r-3][c+3] == piece:
                        return [(r, c), (r-1, c+1), (r-2, c+2), (r-3, c+3)]
        return []

    def _update_status(self):
        if not self.game_active:
            return
        color = P1_COLOR if self.current_player == PLAYER1 else P2_COLOR
        name = self.names[self.current_player]
        if self.ai_thinking:
            self.status_label.config(text=f"🤔 {name} thinking…", fg=color)
        else:
            icon = "🔴" if self.current_player == PLAYER1 else "🟡"
            self.status_label.config(text=f"{icon} {name}'s turn", fg=color)

    def _update_col_indicators(self):
        """Update column arrow indicators to match current player."""
        if not self.game_active or self.ai_thinking or self.animating:
            for lbl in self._col_labels:
                lbl.config(fg=TEXT_DIM)
            return
        valid = self.board.get_valid_columns()
        color = HOVER_P1 if self.current_player == PLAYER1 else HOVER_P2
        for c, lbl in enumerate(self._col_labels):
            if c in valid:
                lbl.config(fg=color if c == self.hover_col else TEXT_DIM)
            else:
                lbl.config(fg=BG)  # hide full columns

    # ─── Interaction ───────────────────────────────────────────

    def _on_hover(self, event):
        col = (event.x - 10) // CELL_SIZE
        if 0 <= col < COLS:
            self.hover_col = col
        else:
            self.hover_col = -1
        if self.game_active:
            self._draw_board()
            self._update_col_indicators()

    def _on_leave(self, _event):
        self.hover_col = -1
        if self.game_active:
            self._draw_board()
            self._update_col_indicators()

    def _on_click(self, event):
        if not self.game_active or self.ai_thinking or self.animating:
            return
        col = (event.x - 10) // CELL_SIZE
        if col < 0 or col >= COLS or col not in self.board.get_valid_columns():
            return
        self._do_move(col)

    def _on_col_click(self, col):
        if not self.game_active or self.ai_thinking or self.animating:
            return
        if col not in self.board.get_valid_columns():
            return
        self._do_move(col)

    def _on_col_enter(self, col):
        self.hover_col = col
        if self.game_active:
            self._draw_board()
            self._update_col_indicators()

    def _on_col_leave(self):
        self.hover_col = -1
        if self.game_active:
            self._draw_board()
            self._update_col_indicators()

    def _do_move(self, col):
        """Execute a move with drop animation."""
        landing_row = -1
        for r in range(ROWS - 1, -1, -1):
            if self.board.grid[r][col] == EMPTY:
                landing_row = r
                break
        if landing_row < 0:
            return

        self.animating = True
        self._animate_drop(col, landing_row, self.current_player, 0)

    def _animate_drop(self, col, landing_row, piece, current_row):
        """Animate piece falling row by row."""
        # Erase previous frame's animated piece
        if current_row > 0:
            pr = current_row - 1
            cx = 10 + col * CELL_SIZE + CELL_SIZE // 2
            cy = 10 + pr * CELL_SIZE + CELL_SIZE // 2
            self.canvas.create_oval(
                cx - PIECE_RADIUS, cy - PIECE_RADIUS,
                cx + PIECE_RADIUS, cy + PIECE_RADIUS,
                fill=EMPTY_COLOR, outline="")

        if current_row <= landing_row:
            # Draw piece at current animation position
            color = COLORS[piece]
            cx = 10 + col * CELL_SIZE + CELL_SIZE // 2
            cy = 10 + current_row * CELL_SIZE + CELL_SIZE // 2
            self.canvas.create_oval(
                cx - PIECE_RADIUS, cy - PIECE_RADIUS,
                cx + PIECE_RADIUS, cy + PIECE_RADIUS,
                fill=color, outline="")
            self.root.after(ANIM_SPEED, self._animate_drop,
                            col, landing_row, piece, current_row + 1)
        else:
            # Animation done — commit
            self.animating = False
            self.board.drop_piece(col, piece)
            self.move_count += 1
            self.move_label.config(text=f"Move {self.move_count}")
            self._draw_board()
            self._after_move()

    def _after_move(self):
        if self.board.is_winner(self.current_player):
            color = P1_COLOR if self.current_player == PLAYER1 else P2_COLOR
            self.status_label.config(
                text=f"🎉 {self.names[self.current_player]} wins!", fg=color)
            self.game_active = False
            self._draw_board()  # redraw to show winning highlight
            self._update_col_indicators()
            return

        if self.board.is_draw():
            self.status_label.config(text="🤝 It's a draw!", fg=TEXT_DIM)
            self.game_active = False
            self._update_col_indicators()
            return

        self.current_player = PLAYER2 if self.current_player == PLAYER1 else PLAYER1
        self._update_status()
        self._update_col_indicators()

        if self.mode == "pvai" and self.current_player == PLAYER2 and self.ai_agent:
            self.ai_thinking = True
            self._update_status()
            self._update_col_indicators()
            threading.Thread(target=self._ai_move, daemon=True).start()

    def _ai_move(self):
        col = self.ai_agent.choose_column(self.board)
        self.root.after(300, self._ai_move_done, col)  # slight delay for feel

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
    app = ConnectFourApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
