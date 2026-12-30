"""Small reference implementations behind the numbers shown in the video.

    uv run python sketch.py     # re-run the simulation and rewrite simulation.json

The merging t-digest follows Algorithm 1 of Dunning & Ertl (arXiv:1902.04023).
KLL, ReqSketch and the k2 t-digest come from the Apache DataSketches library
(a development dependency; it is not needed to render the video).
"""

import json
import math
from pathlib import Path

import numpy as np

SIM_FILE = Path(__file__).parent / "simulation.json"

# ------------------------------------------------------------- worked example
DELTA = 10
BATCH1 = [12, 14, 17, 20, 21, 25, 27, 30, 33, 35, 36, 41, 45, 50, 54, 60, 80, 110, 170, 900]  # response times, ms
ARRIVAL = [35, 20, 110, 41, 27, 60, 12, 900, 33, 50, 17, 80, 25, 45, 14, 170, 36, 21, 54, 30]  # same values, arrival order
BATCH2 = [48, 15, 1400, 29, 38, 16, 65, 23, 130, 44]


# ------------------------------------------------------------ scale functions
def k1(q, d):
    return d / (2 * math.pi) * math.asin(min(1.0, max(-1.0, 2 * q - 1)))


def k1_inv(k, d):
    return 1.0 if k >= d / 4 else (math.sin(2 * math.pi * k / d) + 1) / 2


def scale(name, d, n):
    """(k, k inverse) for one of the paper's four scale functions."""
    if name == "k0":
        return (lambda q: d * q / 2), (lambda k: min(1.0, 2 * k / d))
    if name == "k1":
        return (lambda q: k1(q, d)), (lambda k: k1_inv(k, d))
    clip = lambda q: min(1 - 1e-15, max(1e-15, q))
    if name == "k2":
        z = d / (4 * math.log(n / d) + 24)
        return (lambda q: z * math.log(clip(q) / (1 - clip(q)))), (lambda k: 1 / (1 + math.exp(-k / z)))
    z = d / (4 * math.log(n / d) + 21)

    def k3(q):
        q = clip(q)
        return z * math.log(2 * q) if q <= 0.5 else -z * math.log(2 * (1 - q))
    return k3, (lambda k: math.exp(k / z) / 2 if k <= 0 else 1 - math.exp(-k / z) / 2)


# ------------------------------------------------------------------- t-digest
def merge_pass(means, weights, d, name="k1"):
    """One sorted sweep: grow a cluster until its k-size would exceed 1."""
    order = np.argsort(means, kind="stable")
    m, w = np.asarray(means, float)[order], np.asarray(weights, float)[order]
    n = w.sum()
    k, inv = scale(name, d, n)
    cum = np.concatenate([[0], np.cumsum(w)])
    mass = np.concatenate([[0], np.cumsum(m * w)])
    out_m, out_w, i = [], [], 0
    while i < len(m):
        lim = inv(k(cum[i] / n) + 1) * n
        j = max(i + 1, int(np.searchsorted(cum, lim + 1e-6, side="right")) - 1)
        out_w.append(cum[j] - cum[i])
        out_m.append(m[i] if j == i + 1 else (mass[j] - mass[i]) / (cum[j] - cum[i]))
        i = j
    return np.array(out_m), np.array(out_w)


def digest(data, d, name="k1", buffer=5000):
    """Stream `data` through a buffer; accumulate with 3δ, finish with δ (the paper's stratified merge)."""
    m, w = np.array([]), np.array([])
    for s in range(0, len(data), buffer):
        b = data[s:s + buffer]
        m, w = merge_pass(np.concatenate([m, b]), np.concatenate([w, np.ones(len(b))]), 3 * d, name)
    return merge_pass(m, w, d, name)


def quantile(m, w, q, lo, hi):
    """Half of a cluster's weight lies on each side of its mean; single samples are exact."""
    n = w.sum()
    left = np.cumsum(w) - w
    pos, val = [0.0], [lo]
    for x, c, a in zip(m, w, left):
        if c == 1:
            pos += [a, a + 1 - 1e-9]
            val += [x, x]
        else:
            pos.append(a + c / 2)
            val.append(x)
    return float(np.interp(q * n, pos + [n], val + [hi]))


# ------------------------------------------------------------------- DDSketch
class DDSketch:
    """Logarithmic buckets: any value is reported within a factor of 1 ± alpha."""

    def __init__(self, alpha):
        self.g = (1 + alpha) / (1 - alpha)

    def fit(self, x):
        self.b, self.c = np.unique(np.ceil(np.log(x) / math.log(self.g)).astype(int), return_counts=True)
        return self

    def quantile(self, q):
        i = np.searchsorted(np.cumsum(self.c), q * (self.c.sum() - 1), side="right")
        return 2 * self.g ** self.b[i] / (self.g + 1)


# ----------------------------------------------------------------- simulation
REPEATS = 20
QS = [0.001, 0.01, 0.1, 0.5, 0.9, 0.99, 0.999]


def latencies(rng, n, median=40.0, sigma=0.8):
    return rng.lognormal(math.log(median), sigma, n)


def simulate(n=1_000_000, runs=10):
    from datasketches import kll_doubles_sketch, req_floats_sketch, tdigest_double
    d = 100
    rank = {k: np.zeros(len(QS)) for k in ("k1", "equal", "k2", "k3")}
    size = {k: [] for k in rank}
    names = ("tdigest", "ddsketch", "kll", "req")
    value = {k: np.zeros(3) for k in names}
    bytes_ = {k: [] for k in names}
    for r in range(runs):
        rng = np.random.default_rng(r)
        x = latencies(rng, n)
        s = np.sort(x)
        for name in ("k1", "k2", "k3"):
            m, w = digest(x, d, name)
            size[name].append(len(m))
            est = [quantile(m, w, q, s[0], s[-1]) for q in QS]
            rank[name] += np.abs(np.searchsorted(s, est) / n - QS) / runs
        m, w = digest(x, 2 * size["k1"][-1], "k0")  # k0 makes about δ/2 clusters: same number as k1
        size["equal"].append(len(m))
        est = [quantile(m, w, q, s[0], s[-1]) for q in QS]
        rank["equal"] += np.abs(np.searchsorted(s, est) / n - QS) / runs

        tq = [0.5, 0.99, 0.999]
        true = np.quantile(s, tq)
        t, dd = tdigest_double(200), DDSketch(0.01).fit(x)
        t.update(x)
        got = [("tdigest", t.get_quantile, len(t.serialize())), ("ddsketch", dd.quantile, 8 * len(dd.c))]
        x32 = x.astype(np.float32)
        for _ in range(REPEATS):  # these two flip coins, so average several tries
            k, q = kll_doubles_sketch(200), req_floats_sketch(12, True)
            k.update(x), q.update(x32)
            got += [("kll", k.get_quantile, len(k.serialize())), ("req", q.get_quantile, len(q.serialize()))]
        for nm, ask, sz in got:
            tries = REPEATS if nm in ("kll", "req") else 1
            value[nm] += np.abs(np.array([ask(p) for p in tq]) / true - 1) / runs / tries
            bytes_[nm].append(sz)

    # Two servers: percentiles cannot be averaged, digests can be merged.
    rng = np.random.default_rng(99)
    a, b = latencies(rng, 980_000), latencies(rng, 20_000, median=1000.0, sigma=0.5)
    both = np.sort(np.concatenate([a, b]))
    da, db = digest(a, d), digest(b, d)
    m, w = merge_pass(np.concatenate([da[0], db[0]]), np.concatenate([da[1], db[1]]), d)
    servers = {"p99_a": np.quantile(a, .99), "p99_b": np.quantile(b, .99), "p99_true": np.quantile(both, .99),
               "p99_merged": quantile(m, w, .99, both[0], both[-1])}
    # The hard case of Cormode et al.: magnitudes spread evenly over nearly the whole range of a double.
    x = rng.choice([-1, 1], 1_000_000) * 10.0 ** rng.uniform(-300, 300, 1_000_000)
    s = np.sort(x)
    m, w = digest(x, d)
    hard = [abs(np.searchsorted(s, quantile(m, w, q, s[0], s[-1])) / len(s) - q) for q in QS]
    return {"n": n, "runs": runs, "delta": d, "qs": QS, "rank_error": {k: v.tolist() for k, v in rank.items()},
            "clusters": {k: float(np.mean(v)) for k, v in size.items()}, "value_error": {k: v.tolist() for k, v in value.items()},
            "bytes": {k: float(np.mean(v)) for k, v in bytes_.items()}, "servers": {k: float(v) for k, v in servers.items()},
            "hard_rank_error": [float(h) for h in hard]}


def load_simulation():
    return json.loads(SIM_FILE.read_text())


if __name__ == "__main__":
    sim = simulate()
    SIM_FILE.write_text(json.dumps(sim, indent=1))
    print(json.dumps(sim, indent=1))
