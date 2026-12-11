# frontier-math-harness

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Zenodo DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25083216.svg)](https://doi.org/10.5281/zenodo.25083216)
[![aiXiv:2612.02722](https://img.shields.io/badge/aiXiv-2612.02722-B91C1C.svg)](https://aixiv.online/abs/2612.02722)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0004--8376--4387-a6ce39.svg)](https://orcid.org/0009-0004-8376-4387)

**Verification-gated C++17 & Python search harness for breaking open combinatorial, geometric, and algebraic bounds on commodity CPUs.**

Built by **Shlok Bendkule (l4rp7)** · [Portfolio](https://l4rp7.github.io/) · [ORCID `0009-0004-8376-4387`](https://orcid.org/0009-0004-8376-4387) · [Software DOI `10.5281/zenodo.25083216`](https://doi.org/10.5281/zenodo.25083216) · [Proofs Archive `10.5281/zenodo.24713497`](https://doi.org/10.5281/zenodo.24713497) · [Preprint `aiXiv:2612.02722`](https://aixiv.online/abs/2612.02722) · [VdW Preprint `10.5281/zenodo.25018754`](https://doi.org/10.5281/zenodo.25018754) · [Cubes Preprint `10.5281/zenodo.25019136`](https://doi.org/10.5281/zenodo.25019136) · [Full Proofs Archive](https://github.com/l4rp7/formal-conjectures-proofs)

---

## Why This Exists

Most computational math records fall to one of two bottlenecks: naive brute force explodes exponentially, while heuristic/ML search silently produces near-misses or floating-point illusions.

`frontier-math-harness` enforces a strict **verification-gated search loop** on standard CPUs:

1. **Algebraic / Geometric Reduction** — compress an intractable search space into a structured quotient (polychromatic $\mathbb{Z}_q$ colorings, 1-generator quasi-cyclic polynomials over $\mathbb{F}_q$, exact $\mathbb{Q}(\sqrt{2})$ rotational symmetries, or low-rank Brent tensor factorizations).
2. **Fast Commodity-CPU Search** — incremental $O(\text{deg})$ C++17 tabu search and vectorized NumPy/SIMD sweeps with deterministic seeds.
3. **Zero-Tolerance Exact Verifier Gate** — every candidate must pass an independent, zero-epsilon symbolic or exhaustive verifier before a record is ever claimed.

No GPUs, no clusters, no unverified heuristics.

---

## Verified Scoreboard (December 2026)

| Domain | Record / Resolution | Improvement / Status | Verification Gate |
| :--- | :--- | :--- | :--- |
| **Van der Waerden** | $W(3, 8) \ge 494{,}286$ | **+107.3%** over 19-year 2007 record | Exact monochromatic 8-AP check ($0$ violations) |
| **Van der Waerden** | $W(3, 7) \ge 70{,}361$ | **+44.1%** over 15-year 2011 record | Exact monochromatic 7-AP check ($0$ violations) |
| **Coding Theory ($\mathbb{F}_5$)** | $[80, 9, 52]_5$ | Beats 18.5-year May 2008 CodeTables.de bound ($d=51$) | Exhaustive over all $5^9 - 1 = 1{,}953{,}124$ codewords |
| **Coding Theory ($\mathbb{F}_5$)** | $[84, 9, 55]_5$ & $[83, 9, 54]_5$ | New CodeTables.de $\mathbb{F}_5$ lower bounds | Exhaustive projective check ($488{,}281$ rays) |
| **Discrete Geometry** | **Cubes in Cubes**: $n = 35, 36, 77\text{--}86, 146\text{--}156, 247\text{--}258, 389\text{--}397, 561\text{--}584$ (+ verified $n = 748\text{--}751, 793\text{--}820$) | **Live-credited** on [Erich Friedman's *Cubes in Cubes*](https://erich-friedman.github.io/packing/cubincub/) | Exact $\mathbb{Q}(\sqrt{2})$ 15-axis SAT ($0$ overlaps) |
| **Hypersphere Packing** | Packomania **6D `hsp6` $N = 151$** & `crc_700` ($N = 50, 63, 67$) | New high-dimensional packing records | 65-digit arbitrary-precision distance certificate |
| **Fast Matrix Multiplication** | **19 exact rank records** (13 in v1.4.0 + 6 over $\mathbb{Q}$ in v1.5.0) | Saves 375 multiplications across new $\mathbb{Q}$ tensors | Exact symbolic verification across 457M+ Brent equations |
| **OEIS Conjectures** | [`A212334`](https://oeis.org/A212334) (Bala 2021) & [`A189202`](https://oeis.org/A189202) (Shevelev 2011) | **Accepted live** on OEIS (Dec 2026) | Formal proof + independent computational check |
| **Ramsey / Coverings / Graph Theory** | $R(7, 15) \ge 589$, $C(45, 14, 3) \le 58$, WOW-II `#290`, `#432b`, `#241` | +36 over prior $R(7,15)$ bound; LJCR & WOW-II resolutions | Exact clique/cover/invariant verifiers |

Full certificates, Lean 4 formalizations, Magma scripts, and PDF proofs are permanently archived at [DOI `10.5281/zenodo.24713498`](https://doi.org/10.5281/zenodo.24713498) and [`l4rp7/formal-conjectures-proofs`](https://github.com/l4rp7/formal-conjectures-proofs).

---

## 1-Command Quickstart

Requires `g++` (C++17), `python3` (3.10+), and `numpy`. Runs all three engines end-to-end in **under 3 seconds** on a single CPU core:

```bash
git clone https://github.com/l4rp7/frontier-math-harness.git
cd frontier-math-harness
python3 verify_demo.py
```

Expected output:

```text
================================================================
  frontier-math-harness :: Verification-Gated Smoke Test
  Author: Shlok Bendkule (l4rp7) | ORCID: 0009-0004-8376-4387
================================================================

>>> 1a. Compile C++17 Polychromatic Z_q Tabu Searcher
>>> 1b. Run Polychromatic Z_q Tabu Search (q=19 7-AP & q=43 8-AP)
=== Van der Waerden Polychromatic Z_q Tabu Searcher ===
[Z_19, 7-AP] PASS | mono_APs=0 | non_polychromatic_APs=0 | restarts=1 | iters=102 | time=0.6 ms
[Z_43, 8-AP] PASS | mono_APs=0 | non_polychromatic_APs=0 | restarts=1 | iters=207 | time=6.8 ms

>>> 2. Run Exact Q(sqrt(2)) 15-Axis SAT Verifier (35 unit cubes)
[Exact Q(sqrt(2)) 15-Axis SAT] PASS | n=35 unit cubes | s = 3 + 2*sqrt(2)/3 = 3.942809041582 < 4 | 0 overlaps across 595 pairs | time=341.5 ms

>>> 3. Run Exhaustive GF(5) Linear Code Verifier ([80, 9, 52]_5)
[GF(5) Linear Code] PASS | [80, 9, 52]_5 | rank=9/9 | d=52 (verified across 488,281 projective / 1,953,124 nonzero codewords) | A_52=520, A_53=6080, A_54=9600, A_55=7648 | time=361.2 ms

================================================================
  ALL VERIFICATION GATES PASSED (3/3)
================================================================
```

---

## Architecture & Engines

```text
frontier-math-harness/
├── verify_demo.py                      # 1-command compile + verify smoke test (<10s)
├── engines/
│   ├── vdw_polychromatic_tabu.cpp      # C++17 incremental Z_q polychromatic tabu searcher
│   ├── exact_qsqrt2_cube_sat.py        # Pure-Python exact Q(sqrt(2)) 15-axis SAT verifier
│   └── gfq_qc_code_verifier.py         # Vectorized exhaustive GF(q) linear code verifier
├── CITATION.cff                        # Academic citation metadata (ORCID + Zenodo DOI)
├── LAUNCH_COPY.md                      # Show HN, X/Twitter, and Reddit technical launch notes
└── LICENSE                             # MIT License (Copyright 2026 Shlok Bendkule)
```

### 1. `engines/vdw_polychromatic_tabu.cpp`
Incremental C++17 tabu searcher over $\mathbb{Z}_q$ that finds 3-colorings where every non-constant $k$-term arithmetic progression hits **all 3 colors** (strictly polychromatic $\implies 0$ monochromatic $k$-APs). Reproduces the $\mathbb{Z}_{19}$ (7-AP) and $\mathbb{Z}_{43}$ (8-AP) modular cores underlying the $W(3, 7) \ge 70{,}361$ and $W(3, 8) \ge 494{,}286$ constructions in milliseconds, followed by an independent brute-force $O(q^2 k)$ verifier over all $(a, d) \in \mathbb{Z}_q \times \mathbb{Z}_q^*$.

```bash
g++ -O3 -std=c++17 engines/vdw_polychromatic_tabu.cpp -o vdw_tabu
./vdw_tabu          # runs q=19 (7-AP) and q=43 (8-AP)
./vdw_tabu 43 8 42  # custom (q, k, seed)
```

### 2. `engines/exact_qsqrt2_cube_sat.py`
Zero-dependency exact algebraic verifier in the quadratic number field $\mathbb{Q}(\sqrt{2})$. Represents every coordinate, rotation entry, and projection as $a + b\sqrt{2}$ with exact `fractions.Fraction` components and decides signs via integer comparison of $a^2$ vs $2b^2$. Checks:
- Exact orthonormality $R^\top R = I_3$ for every cube,
- Exact containment of all $8n$ vertices inside $[0, s]^3$,
- Exact 15-axis Separating Axis Theorem (3 + 3 face normals + 9 edge cross-products) across all $\binom{n}{2}$ cube pairs.

### 3. `engines/gfq_qc_code_verifier.py`
Exact $\mathbb{F}_q$ Gaussian elimination + vectorized canonical projective codeword enumeration. For any prime $q$ and dimension $k$, enumerates all $(q^k - 1)/(q - 1)$ projective rays in chunked NumPy batches, scaling by $(q - 1)$ to produce the exact minimum distance $d$ and low-weight spectrum $A_d$. Reproduces the 1-generator quasi-cyclic $[80, 9, 52]_5$ record (index $p = 4$, co-index $m = 20$) in ~0.36s.

---

## Live Credits & External Links

- **Erich Friedman's *Cubes in Cubes*** (live-credited): https://erich-friedman.github.io/packing/cubincub/
- **OEIS `A212334`** (accepted live): https://oeis.org/A212334
- **OEIS `A189202`** (accepted live): https://oeis.org/A189202
- **Zenodo Permanent Archive**: https://doi.org/10.5281/zenodo.24713498
- **Full Proofs & Certificates Repository**: https://github.com/l4rp7/formal-conjectures-proofs
- **Researcher Portfolio**: https://l4rp7.github.io/
- **ORCID**: https://orcid.org/0009-0004-8376-4387

---

## Citation

If you use this harness or reference these bounds, please cite `CITATION.cff` or:

```bibtex
@software{bendkule2026frontier_math_harness,
  author       = {Shlok Bendkule (l4rp7)},
  title        = {frontier-math-harness: Verification-Gated C++17 & Python Search Harness for Breaking Open Combinatorial, Geometric, and Algebraic Bounds},
  year         = {2026},
  month        = dec,
  doi          = {10.5281/zenodo.24713498},
  url          = {https://github.com/l4rp7/frontier-math-harness}
}
```
