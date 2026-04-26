"""Iterative Deepening AI — alpha-beta with increasing depth under a time budget."""

import time
from board import PLAYER1, PLAYER2
from ai import BaseAI, register
from heuristic import evaluate

_OPP = {PLAYER1: PLAYER2, PLAYER2: PLAYER1}


@register("iterative", "Iterative Deepening — deepest search under time pressure", difficulty="grandmaster")
class IterativeDeepeningAI(BaseAI):
    def __init__(self, piece, time_limit=2.0):
        super().__init__(piece)
        self.time_limit = time_limit

    def choose_column(self, board):
        self._deadline = time.time() + self.time_limit
        self._timeout = False
        best_col = board.get_valid_columns()[0]
        depth = 1
        while not self._timeout:
            score, col = self._alphabeta(board, depth, float("-inf"), float("inf"), True)
            if not self._timeout and col is not None:
                best_col = col
            depth += 1
            if depth > 42:
                break
        return best_col

    def _alphabeta(self, board, depth, alpha, beta, maximizing):
        if time.time() >= self._deadline:
            self._timeout = True
            return 0, None

        valid = board.get_valid_columns()
        terminal = board.is_terminal()
        if depth == 0 or terminal:
            if terminal:
                if board.is_winner(self.piece):
                    return 100_000, None
                if board.is_winner(_OPP[self.piece]):
                    return -100_000, None
                return 0, None
            return evaluate(board, self.piece), None

        if maximizing:
            value = float("-inf")
            best = valid[0]
            for col in valid:
                tmp = board.clone()
                tmp.drop_piece(col, self.piece)
                score, _ = self._alphabeta(tmp, depth - 1, alpha, beta, False)
                if self._timeout:
                    return 0, None
                if score > value:
                    value, best = score, col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return value, best
        else:
            value = float("inf")
            best = valid[0]
            for col in valid:
                tmp = board.clone()
                tmp.drop_piece(col, _OPP[self.piece])
                score, _ = self._alphabeta(tmp, depth - 1, alpha, beta, True)
                if self._timeout:
                    return 0, None
                if score < value:
                    value, best = score, col
                beta = min(beta, value)
                if alpha >= beta:
                    break
            return value, best
