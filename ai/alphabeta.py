"""Alpha-Beta Pruning AI — minimax with alpha-beta pruning."""

from board import PLAYER1, PLAYER2
from ai import BaseAI, register
from heuristic import evaluate

_OPP = {PLAYER1: PLAYER2, PLAYER2: PLAYER1}


@register("alphabeta", "Alpha-Beta Pruning — deep strategic search", difficulty="expert")
class AlphaBetaAI(BaseAI):
    def __init__(self, piece, depth=6):
        super().__init__(piece)
        self.depth = depth

    def choose_column(self, board):
        _, col = self._alphabeta(board, self.depth, float("-inf"), float("inf"), True)
        return col

    def _alphabeta(self, board, depth, alpha, beta, maximizing):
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
                if score < value:
                    value, best = score, col
                beta = min(beta, value)
                if alpha >= beta:
                    break
            return value, best
