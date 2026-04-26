"""Connect Four — Shared board evaluation heuristic."""

from board import ROWS, COLS, EMPTY, PLAYER1, PLAYER2


def _get_windows(grid):
    """Yield every window of 4 cells on the board."""
    for r in range(ROWS):
        for c in range(COLS - 3):
            yield [grid[r][c], grid[r][c+1], grid[r][c+2], grid[r][c+3]]
    for r in range(ROWS - 3):
        for c in range(COLS):
            yield [grid[r][c], grid[r+1][c], grid[r+2][c], grid[r+3][c]]
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            yield [grid[r][c], grid[r+1][c+1], grid[r+2][c+2], grid[r+3][c+3]]
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            yield [grid[r][c], grid[r-1][c+1], grid[r-2][c+2], grid[r-3][c+3]]


def _score_window(window, piece):
    opp = PLAYER1 if piece == PLAYER2 else PLAYER2
    pc = window.count(piece)
    oc = window.count(opp)
    ec = window.count(EMPTY)
    if pc == 4:
        return 100
    if pc == 3 and ec == 1:
        return 5
    if pc == 2 and ec == 2:
        return 2
    if oc == 3 and ec == 1:
        return -4
    return 0


def evaluate(board, piece):
    """Return a heuristic score for *piece* on the given board."""
    score = 0
    # Center column preference
    center_col = COLS // 2
    center_count = sum(1 for r in range(ROWS) if board.grid[r][center_col] == piece)
    score += center_count * 3

    for w in _get_windows(board.grid):
        score += _score_window(w, piece)
    return score
