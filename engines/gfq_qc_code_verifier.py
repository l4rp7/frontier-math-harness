#!/usr/bin/env python3
"""
Standalone Exhaustive GF(q) Quasi-Cyclic Linear Code Minimum-Distance Verifier.

Computes exact rank over prime field GF(q) via Gaussian elimination and
exhaustively checks the minimum Hamming weight d across all (q^k - 1) / (q - 1)
projective codewords (representing all q^k - 1 nonzero codewords).

Reproduces the CodeTables.de GF(5) lower-bound record:
  [80, 9, 52]_5  (1-generator quasi-cyclic code, index p=4, co-index m=20,
                  beating the 18.5-year May 2008 record d = 51).

Author: Shlok Bendkule (l4rp7)
ORCID: 0009-0004-8376-4387
License: MIT
"""

from __future__ import annotations

import time
from typing import Dict, Sequence, Tuple
import numpy as np


# Four length-20 cyclic generator polynomials over GF(5) for [80, 9, 52]_5
# (index p = 4, co-index m = 20, dimension k = 9).
QC_GENERATORS_80_9_52_F5: Tuple[Tuple[int, ...], ...] = (
    (3, 2, 2, 4, 4, 1, 2, 2, 4, 4, 1, 4, 3, 1, 4, 0, 1, 2, 1, 0),
    (3, 1, 2, 4, 2, 2, 4, 4, 2, 4, 2, 0, 3, 2, 1, 2, 0, 1, 1, 0),
    (2, 4, 0, 3, 0, 3, 1, 2, 4, 3, 3, 2, 4, 4, 1, 3, 0, 1, 0, 0),
    (2, 2, 2, 2, 1, 1, 1, 1, 3, 3, 3, 3, 3, 3, 3, 3, 1, 1, 1, 1),
)


def build_qc_generator_matrix(
    blocks: Sequence[Sequence[int]], k: int
) -> np.ndarray:
    """Build a k x (p*m) 1-generator quasi-cyclic generator matrix via cyclic shifts."""
    m = len(blocks[0])
    p = len(blocks)
    G = np.zeros((k, p * m), dtype=np.uint8)
    for b_idx, poly in enumerate(blocks):
        vec = np.array(poly, dtype=np.uint8)
        for r in range(k):
            G[r, b_idx * m : (b_idx + 1) * m] = np.roll(vec, r)
    return G


def gfq_rank(G: np.ndarray, q: int) -> int:
    """Exact matrix rank over prime field GF(q)."""
    m = G.astype(np.int64).copy() % q
    rows, cols = m.shape
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if m[i, c] != 0:
                piv = i
                break
        if piv is None:
            continue
        if piv != r:
            m[[r, piv]] = m[[piv, r]]
        inv = pow(int(m[r, c]), -1, q)
        m[r] = (m[r] * inv) % q
        for i in range(rows):
            if i != r and m[i, c] != 0:
                m[i] = (m[i] - m[i, c] * m[r]) % q
        r += 1
        if r == rows:
            break
    return r


def exhaustive_min_distance(
    G: np.ndarray, q: int
) -> Tuple[int, int, int, Dict[int, int]]:
    """
    Exhaustively compute exact minimum Hamming distance d and low-weight
    spectrum of an [n, k]_q linear code over prime field GF(q) via canonical
    projective enumeration of all (q^k - 1) / (q - 1) projective codewords.
    """
    k, n = G.shape
    G16 = G.astype(np.uint16)
    wt_counts = np.zeros(n + 1, dtype=np.int64)
    total_proj = 0

    for p in range(k):
        rem = k - 1 - p
        num_vecs = q ** rem
        total_proj += num_vecs

        chunk_size = 65536
        for start in range(0, num_vecs, chunk_size):
            end = min(start + chunk_size, num_vecs)
            idx = np.arange(start, end, dtype=np.int64)
            msgs = np.zeros((end - start, k), dtype=np.uint16)
            msgs[:, p] = 1
            for j in range(rem):
                msgs[:, p + 1 + j] = (idx % q).astype(np.uint16)
                idx //= q

            cw = (msgs @ G16) % q
            wts = np.count_nonzero(cw, axis=1)
            wt_counts += np.bincount(wts, minlength=n + 1)

    wt_counts *= q - 1
    nonzero_wts = np.nonzero(wt_counts)[0]
    min_d = int(nonzero_wts[0])
    total_nonzero = total_proj * (q - 1)
    assert total_nonzero == (q ** k) - 1
    assert int(wt_counts[:min_d].sum()) == 0
    low_spectrum = {int(w): int(wt_counts[w]) for w in nonzero_wts[:4]}
    return min_d, total_proj, total_nonzero, low_spectrum


def verify_code(name: str, G: np.ndarray, q: int, expected_d: int) -> None:
    t0 = time.perf_counter()
    k, n = G.shape
    rank = gfq_rank(G, q)
    assert rank == k, f"{name}: expected rank {k}, got {rank}"
    d, proj, nonzero, spec = exhaustive_min_distance(G, q)
    assert d == expected_d, f"{name}: expected d={expected_d}, got d={d}"
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    spec_str = ", ".join(f"A_{w}={c}" for w, c in spec.items())
    print(
        f"[GF({q}) Linear Code] PASS | {name} | rank={rank}/{k} | "
        f"d={d} (verified across {proj:,} projective / {nonzero:,} nonzero codewords) | "
        f"{spec_str} | time={elapsed_ms:.1f} ms"
    )


def main() -> None:
    G = build_qc_generator_matrix(QC_GENERATORS_80_9_52_F5, k=9)
    verify_code("[80, 9, 52]_5", G, q=5, expected_d=52)


if __name__ == "__main__":
    main()
