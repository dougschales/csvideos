"""Tiny reference implementations of the KMV and theta sketches.

The scenes compute the numbers they show with this module, so the worked
examples on screen are real. Not meant for production use.
Hashes are whole numbers from 0 to 999, shown on screen as 0.000 to 0.999.
"""

import hashlib

import numpy as np

SALT = 232384  # chosen so that the example is clear (and luckier than usual, as the narration says)
VISITORS = ["ana", "ben", "cleo", "dan", "eve", "finn"] + [f"user{i}" for i in range(7, 41)]


def toy_hash(item: str) -> int:
    return int(hashlib.md5(f"{SALT}{item}".encode()).hexdigest()[:8], 16) * 1000 // 2**32


def kmv(items, k: int) -> list[int]:
    """The k smallest distinct hashes, in order."""
    return sorted({toy_hash(x) for x in items})[:k]


def kmv_estimate(sketch) -> float:
    """Unbiased estimate (k - 1) / U(k), Beyer et al. 2007."""
    return (len(sketch) - 1) * 1000 / sketch[-1]


def theta_sketch(items, k: int) -> tuple[int, list[int]]:
    """(theta, hashes below theta), with theta = the (k+1)th smallest hash."""
    s = kmv(items, k + 1)
    return s[-1], s[:-1]


def theta_estimate(theta: int, kept) -> float:
    return len(kept) * 1000 / theta


def simulated_estimate(n: int, k: int, seed: int) -> int:
    """Estimate for n distinct random hashes: 1/U(1) if k = 1, otherwise (k - 1) / U(k)."""
    u = np.sort(np.random.default_rng(seed).random(n))
    return round(max(k - 1, 1) / u[k - 1])
