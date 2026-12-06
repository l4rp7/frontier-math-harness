# Launch Copy — `l4rp7/frontier-math-harness`

Author: **Shlok Bendkule (l4rp7)** · ORCID: `0009-0004-8376-4387` · Portfolio: https://l4rp7.github.io/ · Zenodo DOI: `10.5281/zenodo.24713498` · Repo: https://github.com/l4rp7/frontier-math-harness

---

## (a) Show HN Post

**Title (76 chars, <= 80):**
```text
Show HN: Verification-gated C++/Python harness for breaking open math bounds
```

**URL:**
```text
https://github.com/l4rp7/frontier-math-harness
```

**First Comment:**
```text
Hi HN — I'm Shlok Bendkule (l4rp7). Over the past few weeks I built a small, verification-gated C++17 + Python search harness to attack open combinatorial, geometric, and algebraic bounds on commodity CPUs, and just open-sourced the core engines and exact verifiers here.

The core design rule is simple: never trust a heuristic or floating-point solver. Every search runs inside an algebraic or geometric reduction (polychromatic Z_q colorings, 1-generator quasi-cyclic polynomials over GF(q), exact Q(sqrt(2)) symmetries) and only accepts candidates that clear a zero-tolerance symbolic or exhaustive verifier.

Using this workflow on standard CPUs, we broke several long-standing bounds (full proofs & certificates archived at DOI 10.5281/zenodo.24713498):
- Van der Waerden: W(3,8) >= 494,286 (+107.3% over the 2007 record) and W(3,7) >= 70,361 (+44.1% over 2011)
- Coding theory over GF(5): [80, 9, 52]_5 (beating an 18.5-year May 2008 CodeTables.de bound), plus [84, 9, 55]_5 and [83, 9, 54]_5
- Discrete geometry: live-credited records on Erich Friedman's "Cubes in Cubes" (n=35, 36, 77-86, 146-156, 247-258, 389-397, 561-584, plus verified n=748-751 and 793-820)
- Hypersphere packing: Packomania 6D hsp6 N=151 (65-digit verified) and crc_700 (N=50, 63, 67)
- Fast matrix multiplication: 19 exact rank records (457M+ Brent equations verified)
- OEIS: accepted live resolutions on A212334 and A189202

If you want to kick the tires locally, `python3 verify_demo.py` compiles the C++17 polychromatic Z_q tabu searcher (reproducing the q=19 7-AP and q=43 8-AP 3-colorings in <10 ms), runs the pure-Python exact Q(sqrt(2)) 15-axis SAT verifier on 35 unit cubes, and exhaustively checks all 1,953,124 nonzero codewords of [80, 9, 52]_5 in under 3 seconds total.

Happy to answer questions about the search heuristics, exact number-field SAT arithmetic, or verification gates!
```

---

## (b) 6-Post X / Twitter Technical Breakdown Thread

**Post 1/6 (Hook + Scoreboard):**
```text
I just open-sourced frontier-math-harness — a verification-gated C++17 & Python search harness that broke decades-old open math bounds on commodity CPUs (zero GPUs).

Highlights:
• W(3,8) >= 494,286 (+107.3% over 2007)
• W(3,7) >= 70,361 (+44.1% over 2011)
• [80, 9, 52]_5 & [84, 9, 55]_5 over GF(5)
• Live-credited Erich Friedman Cubes in Cubes records
• Packomania 6D hsp6 N=151 & 19 FMM rank records

Repo: https://github.com/l4rp7/frontier-math-harness
Thread 🧵👇
```

**Post 2/6 (The Core Principle):**
```text
2/6 Why most computational math searches stall:
- Brute force explodes exponentially.
- Pure heuristics & floating-point optimizers hallucinate near-misses.

Our loop has 3 strict stages:
1. Algebraic/geometric quotient reduction
2. Incremental C++17 / vectorized NumPy search
3. Zero-tolerance exact verifier gate (symbolic or exhaustive)
```

**Post 3/6 (Van der Waerden Polychromatic Z_q Tabu):**
```text
3/6 Engine 1: Van der Waerden polychromatic Z_q tabu search (C++17).

Instead of coloring 500,000 integers directly, we search for strictly polychromatic 3-colorings of Z_q where every non-constant k-AP hits all 3 colors.

On 1 CPU core:
• Z_19 (7-AP): 0 mono APs in 0.6 ms
• Z_43 (8-AP): 0 mono APs in 6.8 ms

These modular cores power our W(3,7) >= 70,361 and W(3,8) >= 494,286 bounds.
```

**Post 4/6 (Exact Q(sqrt(2)) 15-Axis SAT):**
```text
4/6 Engine 2: Zero-epsilon 3D cube packing verifier in Q(sqrt(2)).

Floating-point collision checks lie at 1e-12. So we wrote a pure-Python exact number-field engine: every coordinate is a + b*sqrt(2) with exact Fraction arithmetic, and sign() compares a^2 vs 2*b^2 with exact integers.

Verifies R^T R = I, containment in [0, s]^3, and all 15 SAT axes across 595 pairs for n=35 cubes in 0.34s.
```

**Post 5/6 (Exhaustive GF(5) Coding Theory):**
```text
5/6 Engine 3: Exhaustive GF(q) linear code verifier.

For our [80, 9, 52]_5 quasi-cyclic code (breaking an 18.5-year May 2008 CodeTables.de bound), we compute exact GF(5) rank and enumerate all 488,281 projective rays (= 1,953,124 nonzero codewords) in chunked NumPy.

Result: rank=9/9, d=52 (A_52=520), verified in 0.36s.
```

**Post 6/6 (1-Command Repro + Credits):**
```text
6/6 You can compile and verify all 3 engines on your own laptop in <3 seconds:

git clone https://github.com/l4rp7/frontier-math-harness
cd frontier-math-harness
python3 verify_demo.py

Live credits & permanent archive (Shlok Bendkule / l4rp7, ORCID 0009-0004-8376-4387):
• Portfolio: https://l4rp7.github.io/
• Zenodo DOI: https://doi.org/10.5281/zenodo.24713498
• Cubes in Cubes: https://erich-friedman.github.io/packing/cubincub/
• OEIS: https://oeis.org/A212334 & https://oeis.org/A189202
```

---

## (c) r/MachineLearning & r/math Launch Post

**Title:**
```text
[P] Open-sourcing frontier-math-harness: a verification-gated C++17 & Python search harness that broke open Van der Waerden, GF(5) coding theory, 3D cube packing, and 6D sphere packing bounds on commodity CPUs
```

**Body:**
```markdown
Hi everyone — I'm Shlok Bendkule (`l4rp7`, ORCID `0009-0004-8376-4387`). I just open-sourced the core search and exact verification engines behind a set of recent open-problem record improvements:

**Repository:** https://github.com/l4rp7/frontier-math-harness  
**Permanent Zenodo Archive (all certificates & proofs):** https://doi.org/10.5281/zenodo.24713498  
**Portfolio:** https://l4rp7.github.io/

### Verified Scoreboard (December 2026)
- **Van der Waerden numbers:** $W(3,8) \ge 494{,}286$ (+107.3% over the 2007 record) and $W(3,7) \ge 70{,}361$ (+44.1% over 2011)
- **Coding theory ($\mathbb{F}_5$):** $[80, 9, 52]_5$ (breaking an 18.5-year May 2008 CodeTables.de bound), plus $[84, 9, 55]_5$ and punctured $[83, 9, 54]_5$
- **Discrete geometry (live-credited):** Erich Friedman's [*Cubes in Cubes*](https://erich-friedman.github.io/packing/cubincub/) records ($n = 35, 36, 77\text{--}86, 146\text{--}156, 247\text{--}258, 389\text{--}397, 561\text{--}584$, plus verified $n = 748\text{--}751, 793\text{--}820$)
- **Hypersphere packing:** Packomania 6D `hsp6` $N = 151$ (65-digit verified) and `crc_700` ($N = 50, 63, 67$)
- **Fast matrix multiplication:** 19 exact rank records (457M+ Brent equations verified)
- **OEIS (accepted live):** [`A212334`](https://oeis.org/A212334) and [`A189202`](https://oeis.org/A189202)

### What's in the Repo
Instead of throwing massive GPU clusters at raw search spaces, the harness pairs **algebraic/geometric quotient reductions** with **fast commodity-CPU search** and **zero-tolerance exact verifiers**:

1. `engines/vdw_polychromatic_tabu.cpp` — Incremental C++17 tabu searcher that finds strictly polychromatic 3-colorings of $\mathbb{Z}_{19}$ (7-AP, ~0.6 ms) and $\mathbb{Z}_{43}$ (8-AP, ~6.8 ms) with an independent brute-force verifier confirming 0 monochromatic APs.
2. `engines/exact_qsqrt2_cube_sat.py` — Pure-Python exact $\mathbb{Q}(\sqrt{2})$ 15-axis Separating Axis Theorem verifier (zero floating-point epsilon, zero third-party deps) certifying $n = 35$ unit cubes in side $s = 3 + 2\sqrt{2}/3$ in ~0.34s.
3. `engines/gfq_qc_code_verifier.py` — Vectorized exhaustive $\mathbb{F}_q$ linear code rank + minimum-distance verifier enumerating all $488{,}281$ projective rays ($1{,}953{,}124$ nonzero codewords) of $[80, 9, 52]_5$ in ~0.36s.

### 1-Command Verification (<3 seconds)
```bash
git clone https://github.com/l4rp7/frontier-math-harness
cd frontier-math-harness
python3 verify_demo.py
```

Feedback, PRs, and suggestions for additional open-problem families to add to the verification-gated harness are very welcome!
```
