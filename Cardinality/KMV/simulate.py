"""Overlap of two sets of 1,000,000 items that share 10,000: theta sketch vs HyperLogLog.

    uv run python simulate.py        # about a minute; the numbers shown in S06SetOps came from 60 runs

HyperLogLog can't intersect, so its overlap is |A| + |B| - |A or B|.
"""

import numpy as np

N, SHARED, K, RUNS = 1_000_000, 10_000, 4096, 15


def hll(h, p):
    lead = 64 - np.floor(np.log2((h << np.uint64(p)).astype(np.float64) + 1)).astype(int)
    regs = np.zeros(1 << p, int)
    np.maximum.at(regs, (h >> np.uint64(64 - p)).astype(np.int64), lead)
    return regs


def estimate(regs):
    m = len(regs)
    return 0.7213 / (1 + 1.079 / m) * m * m / np.sum(2.0**-regs)


if __name__ == "__main__":
    out = []
    for seed in range(1, 5):
        rng = np.random.default_rng(seed)
        for _ in range(RUNS):
            h = rng.integers(0, 2**64, 2 * N - SHARED, dtype=np.uint64)
            a, b, row = h[:N], h[N - SHARED:], []
            for p in (12, 15):
                ra, rb = hll(a, p), hll(b, p)
                row.append(estimate(ra) + estimate(rb) - estimate(np.maximum(ra, rb)))
            sa, sb = np.partition(a, K)[:K + 1], np.partition(b, K)[:K + 1]
            theta = min(sa.max(), sb.max())
            row.append(len(np.intersect1d(sa[sa < theta], sb[sb < theta])) / (float(theta) / 2**64))
            out.append(row)
    for name, mean, std in zip(("HLL 3 KB", "HLL 24 KB", "theta 32 KB"), np.mean(out, 0), np.std(out, 0)):
        print(f"{name:12} average {mean:8.0f}   typical error (std) {std:8.0f}")
