

from enum import Enum


class ParentType(int, Enum):
    Content = 0
    Comment = 1


class ReactionType(int, Enum):
    Like = 0    