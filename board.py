"""Connect Four — Board logic."""

ROWS = 6
COLS = 7
EMPTY = 0
PLAYER1 = 1
PLAYER2 = 2


class Board:
    """6×7 Connect Four board."""

    def __init__(self):
        self.grid = [[EMPTY] * COLS for _ in range(ROWS)]
        self.last_move = None  # (row, col)

    def clone(self):
        b = Board()
        b.grid = [row[:] for row in self.grid]
        b.last_move = self.last_move
        return b

    def get_valid_columns(self):
        return [c for c in range(COLS) if self.grid[0][c] == EMPTY]

    def drop_piece(self, col, piece):
        """Drop a piece in column *col*. Returns the row it landed on, or -1 if full."""
        for r in range(ROWS - 1, -1, -1):
            if self.grid[r][col] == EMPTY:
                self.grid[r][col] = piece
                self.last_move = (r, col)
                return r
        return -1

    def is_winner(self, piece):
        """Check if *piece* has four in a row."""
        g = self.grid
        # Horizontal
        for r in range(ROWS):
            for c in range(COLS - 3):
                if g[r][c] == g[r][c+1] == g[r][c+2] == g[r][c+3] == piece:
                    return True
        # Vertical
        for r in range(ROWS - 3):
            for c in range(COLS):
                if g[r][c] == g[r+1][c] == g[r+2][c] == g[r+3][c] == piece:
                    return True
        # Diagonal ↘
        for r in range(ROWS - 3):
            for c in range(COLS - 3):
                if g[r][c] == g[r+1][c+1] == g[r+2][c+2] == g[r+3][c+3] == piece:
                    return True
        # Diagonal ↙
        for r in range(3, ROWS):
            for c in range(COLS - 3):
                if g[r][c] == g[r-1][c+1] == g[r-2][c+2] == g[r-3][c+3] == piece:
                    return True
        return False

    def is_draw(self):
        return len(self.get_valid_columns()) == 0

    def is_terminal(self):
        return self.is_winner(PLAYER1) or self.is_winner(PLAYER2) or self.is_draw()
