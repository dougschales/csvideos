"""Tiny reference implementations of Count-Min and its variants.

The scenes take every number they show from this module, so the worked
examples on screen are real. Not meant for production use.

    uv run python sketch.py     # re-run the simulations, rewrite simulation.json
"""

import hashlib
import json
import math
import random
from collections import Counter
from pathlib import Path

# ------------------------------------------------------------ worked example
W, D = 8, 3        # 8 counters per row, 3 rows
SALT = 97038         # chosen so the first few searches make a clear example
COUNTS = {"tea": 9, "milk": 5, "rice": 4, "fish": 3, "cake": 2, "corn": 2, "soup": 1, "plum": 1}


def toy_hash(item: str, row: int, salt: int | None = None) -> int:
    salt = SALT if salt is None else salt
    return hashlib.blake2b(f"{salt}:{row}:{item}".encode(), digest_size=8).digest()[0] % W


def cells(item: str, salt: int | None = None) -> list[int]:
    """The column this item uses in each row."""
    return [toy_hash(item, r, salt) for r in range(D)]


def stream() -> list[str]:
    """The searches in arrival order: tea, milk first, then the rest shuffled."""
    rest = [x for x, c in COUNTS.items() for _ in range(c - (x in ("tea", "milk")))]
    random.Random(7).shuffle(rest)
    return ["tea", "milk"] + rest


def count_min(items, salt: int | None = None, conservative=False) -> list[list[int]]:
    t = [[0] * W for _ in range(D)]
    for x in items:
        cs = cells(x, salt)
        low = min(t[r][c] for r, c in enumerate(cs))
        for r, c in enumerate(cs):
            if not conservative or t[r][c] == low:
                t[r][c] += 1
    return t


def query(t, item: str, salt: int | None = None) -> int:
    return min(t[r][c] for r, c in enumerate(cells(item, salt)))


# ---------------------------------------------------------------- simulation
SIM_FILE = Path(__file__).parent / "simulation.json"
SIM_N, SIM_ITEMS, SIM_BYTES, SIM_ROWS = 1_000_000, 100_000, 64 * 1024, 4


def zipf_stream(seed=1):
    rng = random.Random(seed)
    weights = [1 / (i + 1) for i in range(SIM_ITEMS)]
    return rng.choices(range(SIM_ITEMS), weights, k=SIM_N)


def hashes(width, rows, seed):
    rng = random.Random(seed)
    return [[rng.randrange(width) for _ in range(SIM_ITEMS)] for _ in range(rows)]


def sim_cm(xs, conservative, seed=2):
    """32-bit counters."""
    w = SIM_BYTES // 4 // SIM_ROWS
    hs, t = hashes(w, SIM_ROWS, seed), [[0] * w for _ in range(SIM_ROWS)]
    for x in xs:
        if conservative:
            v = min(row[h[x]] for row, h in zip(t, hs)) + 1
            for row, h in zip(t, hs):
                if row[h[x]] < v:
                    row[h[x]] = v
        else:
            for row, h in zip(t, hs):
                row[h[x]] += 1
    return lambda x: min(row[h[x]] for row, h in zip(t, hs))


def salsa_add(vals, lev, i):
    """Add 1 to cell i. A block of 2^lev cells shares one 8*2^lev-bit counter; overflow merges by maximum."""
    l = lev[i]
    a = i >> l << l
    v = vals[a] + 1
    while v >> (8 << l):  # overflow: join the neighbouring block
        l += 1
        a = i >> l << l
        v = max(v, *vals[a:a + (1 << l)])
        for j in range(a, a + (1 << l)):
            lev[j], vals[j] = l, 0
    vals[a] = v


def sim_salsa(xs, seed=2):
    """8-bit counters plus one merge bit each."""
    w = int(SIM_BYTES * 8 / 9 / SIM_ROWS) // 8 * 8
    hs = hashes(w, SIM_ROWS, seed)
    vals, levs = [[0] * w for _ in hs], [[0] * w for _ in hs]
    for x in xs:
        for v, l, h in zip(vals, levs, hs):
            salsa_add(v, l, h[x])
    return lambda x: min(v[h[x] >> l[h[x]] << l[h[x]]] for v, l, h in zip(vals, levs, hs))


def sim_elastic(xs, lam=8, heavy=0.25, seed=2):
    """Basic Elastic Sketch: one flow per heavy bucket, one row of saturating 8-bit counters."""
    nb = int(SIM_BYTES * heavy / 12.125)  # 32-bit ID, 32-bit votes for, 32-bit votes against, 1 flag bit
    w = int(SIM_BYTES * (1 - heavy))
    (hb,), (hl,) = hashes(nb, 1, seed), hashes(w, 1, seed + 1)
    key, pos, neg, flag, light = [None] * nb, [0] * nb, [0] * nb, [False] * nb, [0] * w

    def to_light(x, n):
        light[hl[x]] = min(255, light[hl[x]] + n)

    for x in xs:
        b = hb[x]
        if key[b] is None:
            key[b], pos[b] = x, 1
        elif key[b] == x:
            pos[b] += 1
        else:
            neg[b] += 1
            if neg[b] < lam * pos[b]:
                to_light(x, 1)
            else:
                to_light(key[b], pos[b])
                key[b], pos[b], neg[b], flag[b] = x, 1, 1, True

    def q(x):
        b = hb[x]
        if key[b] == x:
            return pos[b] + (light[hl[x]] if flag[b] else 0)
        return light[hl[x]]
    return q


def simulate():
    xs = zipf_stream()
    true = Counter(xs)
    out = {"N": SIM_N, "distinct": len(true), "bytes": SIM_BYTES, "rows": SIM_ROWS, "mean_error": {}, "under": {}}
    for name, q in (("cm", sim_cm(xs, False)), ("cu", sim_cm(xs, True)), ("salsa", sim_salsa(xs)),
                    ("elastic", sim_elastic(xs))):
        out["mean_error"][name] = sum(abs(q(x) - c) for x, c in true.items()) / len(true)
        out["under"][name] = sum(q(x) < c for x, c in true.items())
        if name == "cm":  # (true, estimate) pairs for the scatter plot, evenly spread over the log-rank
            ranked = [x for x, _ in true.most_common()]
            idx = sorted({int(len(ranked) ** (k / 160)) - 1 for k in range(161)})
            out["points"] = [(true[ranked[i]], q(ranked[i])) for i in idx]
    return out


def load_simulation() -> dict:
    return json.loads(SIM_FILE.read_text())


if __name__ == "__main__":
    result = simulate()
    SIM_FILE.write_text(json.dumps(result, indent=1))
    print({k: v for k, v in result.items() if k != "points"})
    print(result["points"][::8])
