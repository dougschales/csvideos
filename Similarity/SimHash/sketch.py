"""Tiny reference SimHash, used to compute every number of the worked example.

Not meant for production use.
"""

import hashlib
import math

SALT = 756980  # chosen so that the 8-bit example has no ties and shows typical distances
TEXT_A = "the quick brown fox jumps over the lazy dog"
TEXT_B = "the quick brown fox leaps over the lazy dog"
TEXT_C = "my cat sleeps on the warm sofa all day"


def shingles(text: str, w: int = 2) -> list[str]:
    """All runs of w neighbouring words, in order, without repeats."""
    words = text.split()
    return list(dict.fromkeys(" ".join(words[i:i + w]) for i in range(len(words) - w + 1)))


def hash_bits(item: str, n: int = 8) -> list[int]:
    """The first n bits (at most 128) of an ordinary hash."""
    v = int(hashlib.md5(f"{SALT}:{item}".encode()).hexdigest(), 16)
    return [(v >> (127 - i)) & 1 for i in range(n)]


def totals(items, n: int = 8) -> list[int]:
    """Add up the votes: a 1 bit counts +1, a 0 bit counts -1."""
    return [sum(2 * b - 1 for b in col) for col in zip(*[hash_bits(x, n) for x in items])]


def simhash(items, n: int = 8) -> list[int]:
    return [int(t > 0) for t in totals(items, n)]


def distance(a, b) -> int:
    """Hamming distance: the number of positions that differ."""
    return sum(x != y for x, y in zip(a, b))


def angle(a, b) -> float:
    """Angle in degrees between two sets, seen as 0/1 vectors."""
    a, b = set(a), set(b)
    return math.degrees(math.acos(len(a & b) / math.sqrt(len(a) * len(b))))
