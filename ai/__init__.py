"""Connect Four — AI base class and registry."""

from abc import ABC, abstractmethod

# Registry: name -> (AI class, difficulty_order)
AI_REGISTRY = {}

# Difficulty levels in display order
DIFFICULTY_LEVELS = [
    ("easy", "🟢 Easy"),
    ("medium", "🟡 Medium"),
    ("hard", "🟠 Hard"),
    ("expert", "🔴 Expert"),
    ("master", "🟣 Master"),
    ("grandmaster", "💀 Grandmaster"),
]

DIFFICULTY_LABELS = dict(DIFFICULTY_LEVELS)


def register(name, description=None, difficulty="medium"):
    """Decorator to register an AI class with a difficulty level."""
    order = [d[0] for d in DIFFICULTY_LEVELS]
    def decorator(cls):
        cls.ai_name = name
        cls.ai_description = description or name
        cls.ai_difficulty = difficulty
        cls.ai_difficulty_label = DIFFICULTY_LABELS.get(difficulty, difficulty)
        cls.ai_order = order.index(difficulty) if difficulty in order else 99
        AI_REGISTRY[name] = cls
        return cls
    return decorator


def get_ais_sorted():
    """Return AI classes sorted by difficulty."""
    return sorted(AI_REGISTRY.values(), key=lambda c: c.ai_order)


class BaseAI(ABC):
    """Abstract base class for Connect Four AI."""

    def __init__(self, piece):
        self.piece = piece

    @abstractmethod
    def choose_column(self, board):
        """Return the column index to drop a piece in."""
        ...
