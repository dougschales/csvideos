"""Tiny reference implementations of HyperLogLog and UltraLogLog registers.

The scenes compute every number they show with this module, so the worked
examples on screen are real. Not meant for production use.
"""

import hashlib
import math
import random

P = 3              # index bits in the worked example
M = 1 << P         # 8 registers
HASH_BITS = 12     # shortened hash shown on screen
SALT = 1400530           # chosen so the first few visitors make a clear example
VISITORS = ["ana", "ben", "cleo", "dan"] + [f"user{i}" for i in range(5, 41)]


def toy_hash(item: str, salt: int | None = None) -> str:
    """12-bit hash of `item`, as a string of 0s and 1s."""
    salt = SALT if salt is None else salt
    d = hashlib.blake2b(f"{salt}:{item}".encode(), digest_size=8).digest()
    return f"{int.from_bytes(d, 'big') >> (64 - HASH_BITS):0{HASH_BITS}b}"


def rho(bits: str) -> int:
    """Position of the first 1 (leading zeros + 1)."""
    return len(bits) - len(bits.lstrip("0")) + 1


def split(item: str, salt: int | None = None) -> tuple[int, int]:
    """(register index, update value) of an item."""
    h = toy_hash(item, salt)
    return int(h[:P], 2), rho(h[P:])


def hll(items, salt: int | None = None) -> list[int]:
    regs = [0] * M
    for x in items:
        i, k = split(x, salt)
        regs[i] = max(regs[i], k)
    return regs


def alpha(m: int) -> float:
    """Bias correction constant, equation (3) of the HyperLogLog paper."""
    # The integral over [0, inf) is mapped to [0, 1) with u = t / (1 - t).
    n, s = 20000, 0.0
    for j in range(n):
        t = (j + 0.5) / n
        u = t / (1 - t)
        s += math.log2((2 + u) / (1 + u)) ** m / (1 - t) ** 2
    return 1 / (m * s / n)


def estimate(regs) -> float:
    m = len(regs)
    return alpha(m) * m * m / sum(2.0 ** -r for r in regs)


def ull_update(r: int, k: int) -> int:
    """UltraLogLog register update: r = 4u + 2[u-1 seen] + [u-2 seen]."""
    seen = {k}
    u = r >> 2
    if u:
        seen.add(u)
        if r & 2:
            seen.add(u - 1)
        if r & 1:
            seen.add(u - 2)
    u = max(seen)
    return 4 * u + 2 * (u - 1 in seen) + (u - 2 in seen)


def improved_estimate(regs) -> float:
    """Ertl's improved estimator (2017): no bias bump between small and large counts.

    The correction for saturated registers is left out; it only matters near 2^64.
    """
    m = len(regs)
    x = regs.count(0) / m
    if x == 1:
        return 0.0
    sigma, y, prev = x, 1.0, None
    while sigma != prev:
        x, prev = x * x, sigma
        sigma += x * y
        y += y
    return m * m / (2 * math.log(2)) / (m * sigma + sum(2.0 ** -r for r in regs if r))


def simulate(m: int, checkpoints, seed: int) -> list[float]:
    """Relative error of one simulated HyperLogLog run at each distinct count."""
    rng = random.Random(seed)
    regs, out, n = [0] * m, [], 0
    for c in checkpoints:
        while n < c:
            i = rng.randrange(m)
            k = 65 - rng.getrandbits(64).bit_length()
            regs[i] = max(regs[i], k)
            n += 1
        out.append(improved_estimate(regs) / n - 1)
    return out


def one_register(n: int, seed: int) -> int:
    """Record (largest update value) after n distinct random hashes."""
    rng = random.Random(seed)
    return max(65 - rng.getrandbits(64).bit_length() for _ in range(n))
