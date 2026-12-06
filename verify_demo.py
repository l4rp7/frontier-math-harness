#!/usr/bin/env python3
"""
1-Command End-to-End Verification Smoke Test for frontier-math-harness.

Compiles and runs all three verification-gated engines in <10 seconds:
  1. C++17 Polychromatic Z_q Tabu Searcher (q=19 7-AP & q=43 8-AP)
  2. Exact Q(sqrt(2)) 15-Axis SAT Unit-Cube Packing Verifier (n=35, s=3+2*sqrt(2)/3)
  3. Exhaustive GF(5) Quasi-Cyclic Linear Code Verifier ([80, 9, 52]_5)

Author: Shlok Bendkule (l4rp7)
ORCID: 0009-0004-8376-4387
License: MIT
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run_step(title: str, cmd: list[str]) -> float:
    print(f"\n>>> {title}", flush=True)
    t0 = time.perf_counter()
    proc = subprocess.run(cmd, cwd=ROOT, text=True)
    dt = time.perf_counter() - t0
    if proc.returncode != 0:
        print(f"FAIL: {title} exited with code {proc.returncode}", flush=True)
        sys.exit(proc.returncode)
    return dt


def make_exec_build_dir() -> Path:
    """Return a temporary directory on an executable filesystem."""
    candidates = [None, str(ROOT), str(Path.home())]
    for base in candidates:
        try:
            d = Path(tempfile.mkdtemp(prefix=".fmh_build_", dir=base))
            probe = d / "probe.sh"
            probe.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            probe.chmod(0o700)
            res = subprocess.run([str(probe)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            probe.unlink(missing_ok=True)
            if res.returncode == 0:
                return d
            shutil.rmtree(d, ignore_errors=True)
        except OSError:
            continue
    raise RuntimeError("Could not find an executable directory to compile C++17 binary.")


def main() -> None:
    t_total = time.perf_counter()
    print("================================================================", flush=True)
    print("  frontier-math-harness :: Verification-Gated Smoke Test", flush=True)
    print("  Author: Shlok Bendkule (l4rp7) | ORCID: 0009-0004-8376-4387", flush=True)
    print("================================================================", flush=True)

    build_dir = make_exec_build_dir()
    try:
        vdw_bin = str(build_dir / "vdw_polychromatic_tabu")
        t_compile = run_step(
            "1a. Compile C++17 Polychromatic Z_q Tabu Searcher",
            [
                "g++",
                "-O3",
                "-std=c++17",
                "-Wall",
                "-Wextra",
                str(ROOT / "engines" / "vdw_polychromatic_tabu.cpp"),
                "-o",
                vdw_bin,
            ],
        )
        t_vdw = run_step(
            "1b. Run Polychromatic Z_q Tabu Search (q=19 7-AP & q=43 8-AP)",
            [vdw_bin],
        )
    finally:
        shutil.rmtree(build_dir, ignore_errors=True)

    t_sat = run_step(
        "2. Run Exact Q(sqrt(2)) 15-Axis SAT Verifier (35 unit cubes)",
        [sys.executable, str(ROOT / "engines" / "exact_qsqrt2_cube_sat.py")],
    )

    t_gf5 = run_step(
        "3. Run Exhaustive GF(5) Linear Code Verifier ([80, 9, 52]_5)",
        [sys.executable, str(ROOT / "engines" / "gfq_qc_code_verifier.py")],
    )

    total = time.perf_counter() - t_total
    print("\n================================================================", flush=True)
    print("  ALL VERIFICATION GATES PASSED (3/3)", flush=True)
    print(f"  - C++17 VdW Z_q Tabu (compile + run) : {t_compile + t_vdw:.2f}s", flush=True)
    print(f"  - Exact Q(sqrt(2)) 15-Axis SAT       : {t_sat:.2f}s", flush=True)
    print(f"  - Exhaustive GF(5) [80, 9, 52]_5     : {t_gf5:.2f}s", flush=True)
    print(f"  - Total wall time                    : {total:.2f}s", flush=True)
    print("================================================================", flush=True)


if __name__ == "__main__":
    main()
