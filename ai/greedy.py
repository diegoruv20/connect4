"""Greedy AI — picks the move with the best immediate heuristic score."""

from ai import BaseAI, register
from heuristic import evaluate


@register("greedy", "Greedy — picks the best immediate move", difficulty="medium")
class GreedyAI(BaseAI):
    def choose_column(self, board):
        best_score = float("-inf")
        best_col = board.get_valid_columns()[0]
        for col in board.get_valid_columns():
            tmp = board.clone()
            tmp.drop_piece(col, self.piece)
            score = evaluate(tmp, self.piece)
            if score > best_score:
                best_score = score
                best_col = col
        return best_col
