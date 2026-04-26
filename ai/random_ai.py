"""Random AI — picks a random valid column."""

import random
from ai import BaseAI, register


@register("random", "Random — picks any open column", difficulty="easy")
class RandomAI(BaseAI):
    def choose_column(self, board):
        return random.choice(board.get_valid_columns())
