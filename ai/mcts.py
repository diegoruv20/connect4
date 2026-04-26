"""Monte Carlo Tree Search AI."""

import math
import random
import time
from board import PLAYER1, PLAYER2
from ai import BaseAI, register

_OPP = {PLAYER1: PLAYER2, PLAYER2: PLAYER1}


class _MCTSNode:
    __slots__ = ("board", "piece", "parent", "move", "children", "visits", "wins", "untried")

    def __init__(self, board, piece, parent=None, move=None):
        self.board = board
        self.piece = piece  # whose turn it is to play next
        self.parent = parent
        self.move = move
        self.children = []
        self.visits = 0
        self.wins = 0.0
        self.untried = list(board.get_valid_columns())
        random.shuffle(self.untried)

    def ucb1(self, explore=1.41):
        if self.visits == 0:
            return float("inf")
        return (self.wins / self.visits) + explore * math.sqrt(
            math.log(self.parent.visits) / self.visits
        )

    def best_child(self):
        return max(self.children, key=lambda c: c.ucb1())

    def expand(self):
        col = self.untried.pop()
        child_board = self.board.clone()
        child_board.drop_piece(col, self.piece)
        child = _MCTSNode(child_board, _OPP[self.piece], parent=self, move=col)
        self.children.append(child)
        return child

    def is_fully_expanded(self):
        return len(self.untried) == 0


@register("mcts", "MCTS — learns by simulating thousands of games", difficulty="master")
class MCTSAI(BaseAI):
    def __init__(self, piece, time_limit=2.0):
        super().__init__(piece)
        self.time_limit = time_limit

    def choose_column(self, board):
        root = _MCTSNode(board.clone(), self.piece)
        deadline = time.time() + self.time_limit

        while time.time() < deadline:
            node = root
            # Selection
            while node.is_fully_expanded() and node.children:
                node = node.best_child()
            # Expansion
            if not node.is_fully_expanded() and not node.board.is_terminal():
                node = node.expand()
            # Simulation
            result = self._simulate(node.board.clone(), node.piece)
            # Backpropagation
            while node is not None:
                node.visits += 1
                if result == self.piece:
                    node.wins += 1.0
                elif result == 0:
                    node.wins += 0.5
                node = node.parent

        if not root.children:
            return random.choice(board.get_valid_columns())
        return max(root.children, key=lambda c: c.visits).move

    def _simulate(self, board, current):
        while not board.is_terminal():
            col = random.choice(board.get_valid_columns())
            board.drop_piece(col, current)
            current = _OPP[current]
        if board.is_winner(PLAYER1):
            return PLAYER1
        if board.is_winner(PLAYER2):
            return PLAYER2
        return 0
