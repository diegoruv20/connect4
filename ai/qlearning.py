"""Q-Learning (Reinforcement Learning) AI for Connect Four.

Uses feature-based state representation to keep the Q-table tractable.
Trains via self-play and persists the Q-table to a JSON file.
"""

import json
import math
import os
import random

from board import Board, ROWS, COLS, EMPTY, PLAYER1, PLAYER2
from ai import BaseAI, register
from heuristic import evaluate

_OPP = {PLAYER1: PLAYER2, PLAYER2: PLAYER1}
_QTABLE_PATH = os.path.join(os.path.dirname(__file__), "..", "qtable.json")


def _extract_features(board, piece):
    """Extract a compact feature tuple from the board for the given piece."""
    opp = _OPP[piece]
    my2 = my3 = my4 = op2 = op3 = op4 = 0
    center_mine = 0
    center_col = COLS // 2
    g = board.grid

    for r in range(ROWS):
        if g[r][center_col] == piece:
            center_mine += 1

    # Count patterns in all windows
    for r in range(ROWS):
        for c in range(COLS - 3):
            w = [g[r][c], g[r][c+1], g[r][c+2], g[r][c+3]]
            _count_window(w, piece, opp, locals_ref := [my2, my3, my4, op2, op3, op4])
            my2, my3, my4, op2, op3, op4 = locals_ref
    for r in range(ROWS - 3):
        for c in range(COLS):
            w = [g[r][c], g[r+1][c], g[r+2][c], g[r+3][c]]
            _count_window(w, piece, opp, locals_ref := [my2, my3, my4, op2, op3, op4])
            my2, my3, my4, op2, op3, op4 = locals_ref
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            w = [g[r][c], g[r+1][c+1], g[r+2][c+2], g[r+3][c+3]]
            _count_window(w, piece, opp, locals_ref := [my2, my3, my4, op2, op3, op4])
            my2, my3, my4, op2, op3, op4 = locals_ref
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            w = [g[r][c], g[r-1][c+1], g[r-2][c+2], g[r-3][c+3]]
            _count_window(w, piece, opp, locals_ref := [my2, my3, my4, op2, op3, op4])
            my2, my3, my4, op2, op3, op4 = locals_ref

    # Discretize into buckets to limit state space
    return (
        min(my2, 5), min(my3, 3), min(my4, 1),
        min(op2, 5), min(op3, 3), min(op4, 1),
        center_mine,
    )


def _count_window(w, piece, opp, ref):
    pc = w.count(piece)
    oc = w.count(opp)
    ec = w.count(EMPTY)
    if oc == 0:
        if pc == 2 and ec == 2:
            ref[0] += 1
        elif pc == 3 and ec == 1:
            ref[1] += 1
        elif pc == 4:
            ref[2] += 1
    if pc == 0:
        if oc == 2 and ec == 2:
            ref[3] += 1
        elif oc == 3 and ec == 1:
            ref[4] += 1
        elif oc == 4:
            ref[5] += 1


def _state_key(features, valid_cols):
    """Create a hashable state key."""
    return str((features, tuple(sorted(valid_cols))))


@register("qlearning", "Q-Learning — reinforcement learning trained via self-play", difficulty="hard")
class QLearningAI(BaseAI):
    def __init__(self, piece, alpha=0.1, gamma=0.95, epsilon=0.0):
        super().__init__(piece)
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon  # 0 for playing, >0 for training
        self.qtable = {}
        self._load()

    def _load(self):
        if os.path.exists(_QTABLE_PATH):
            try:
                with open(_QTABLE_PATH, "r") as f:
                    self.qtable = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.qtable = {}

    def save(self):
        with open(_QTABLE_PATH, "w") as f:
            json.dump(self.qtable, f)

    def _get_q(self, state, action):
        return self.qtable.get(state, {}).get(str(action), 0.0)

    def _set_q(self, state, action, value):
        if state not in self.qtable:
            self.qtable[state] = {}
        self.qtable[state][str(action)] = value

    def choose_column(self, board):
        valid = board.get_valid_columns()
        features = _extract_features(board, self.piece)
        state = _state_key(features, valid)

        if random.random() < self.epsilon:
            return random.choice(valid)

        best_q = float("-inf")
        best_col = valid[0]
        for col in valid:
            q = self._get_q(state, col)
            if q > best_q:
                best_q = q
                best_col = col
        return best_col

    def learn(self, state, action, reward, next_state, next_valid, done):
        old_q = self._get_q(state, action)
        if done:
            target = reward
        else:
            max_next = max(
                (self._get_q(next_state, a) for a in next_valid),
                default=0.0,
            )
            target = reward + self.gamma * max_next
        new_q = old_q + self.alpha * (target - old_q)
        self._set_q(state, action, new_q)


def train(episodes=50000, verbose=True, progress_callback=None):
    """Train the Q-learning agent via self-play."""
    agent1 = QLearningAI(PLAYER1, epsilon=0.3)
    agent2 = QLearningAI(PLAYER2, epsilon=0.3)
    # Share the same Q-table (features are relative to piece)
    agent2.qtable = agent1.qtable

    wins = {PLAYER1: 0, PLAYER2: 0, 0: 0}

    for ep in range(episodes):
        board = Board()
        agents = {PLAYER1: agent1, PLAYER2: agent2}
        current = PLAYER1
        history = []  # (agent, state, action)

        while not board.is_terminal():
            agent = agents[current]
            valid = board.get_valid_columns()
            features = _extract_features(board, agent.piece)
            state = _state_key(features, valid)
            col = agent.choose_column(board)
            history.append((agent, state, col))
            board.drop_piece(col, current)
            current = _OPP[current]

        # Determine winner
        if board.is_winner(PLAYER1):
            winner = PLAYER1
        elif board.is_winner(PLAYER2):
            winner = PLAYER2
        else:
            winner = 0
        wins[winner] += 1

        # Assign rewards and train
        for i, (agent, state, action) in enumerate(history):
            if winner == agent.piece:
                reward = 1.0
            elif winner == 0:
                reward = 0.3
            else:
                reward = -1.0

            if i + 2 < len(history):
                next_agent, next_state, _ = history[i + 2]
                next_valid = [str(c) for c in range(COLS)]
                agent.learn(state, action, reward, next_state, next_valid, False)
            else:
                agent.learn(state, action, reward, "", [], True)

        # Decay epsilon
        if ep % 5000 == 4999:
            agent1.epsilon = max(0.05, agent1.epsilon * 0.8)
            agent2.epsilon = agent1.epsilon

        if verbose and ep % 10000 == 9999:
            total = ep + 1
            print(f"  Episode {total}/{episodes} | "
                  f"P1 wins: {wins[PLAYER1]} | P2 wins: {wins[PLAYER2]} | "
                  f"Draws: {wins[0]} | ε: {agent1.epsilon:.3f}")

        if progress_callback and ep % 1000 == 999:
            progress_callback(ep + 1, episodes)

    agent1.save()
    if verbose:
        print(f"\n  Training complete! Q-table saved ({len(agent1.qtable)} states).")
    return agent1
