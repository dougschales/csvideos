"""Tiny reference MinHash, used to compute every number of the worked example.

Not meant for production use. Hashes are whole numbers from 0 to 999.
"""

import hashlib

SALT = 3  # chosen so that the first two hash functions show one match and one mismatch
TEXT_A = "the quick brown fox jumps over the lazy dog"
TEXT_B = "the quick brown fox leaps over the lazy dog"


def shingles(text: str, w: int = 2) -> list[str]:
    """All runs of w neighbouring words, in order, without repeats."""
    words = text.split()
    return list(dict.fromkeys(" ".join(words[i:i + w]) for i in range(len(words) - w + 1)))


def toy_hash(i: int, item: str) -> int:
    """Hash function number i."""
    return int(hashlib.md5(f"{SALT}:{i}:{item}".encode()).hexdigest()[:8], 16) * 1000 // 2**32


def signature(items, n: int = 10) -> list[int]:
    return [min(toy_hash(i, x) for x in items) for i in range(n)]


def jaccard(a, b) -> float:
    return len(set(a) & set(b)) / len(set(a) | set(b))


def meet(s: float, bands: int = 20, rows: int = 5) -> float:
    """Chance that two items of similarity s share at least one bucket."""
    return 1 - (1 - s**rows) ** bands
