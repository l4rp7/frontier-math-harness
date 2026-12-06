#!/usr/bin/env python3
"""
Exact Symbolic Q(sqrt(2)) 15-Axis Separating Axis Theorem (SAT) Verifier
for 3D Unit-Cube Packings in a Cube.

Zero external dependencies (pure Python stdlib using exact integer/Fraction
arithmetic in the quadratic number field Q(sqrt(2))). Eliminates floating-point
epsilon error completely.

Reproduces the exact Q(sqrt(2)) certificate for n = 35 unit cubes packed in a
cube of side s = 3 + 2*sqrt(2)/3 (~3.942809041582 < 4), corresponding to the
Erich Friedman "Cubes in Cubes" live-credited quadratic packing family.

Author: Shlok Bendkule (l4rp7)
ORCID: 0009-0004-8376-4387
License: MIT
"""

from __future__ import annotations

from fractions import Fraction
from typing import List, Sequence, Tuple
import time


class QSqrt2:
    """Exact element a + b*sqrt(2) in Q(sqrt(2)) with a, b in Q."""

    __slots__ = ("a", "b")

    def __init__(self, a: Fraction | int = 0, b: Fraction | int = 0) -> None:
        self.a = a if isinstance(a, Fraction) else Fraction(a)
        self.b = b if isinstance(b, Fraction) else Fraction(b)

    def __add__(self, other: QSqrt2 | Fraction | int) -> QSqrt2:
        if not isinstance(other, QSqrt2):
            other = QSqrt2(other)
        return QSqrt2(self.a + other.a, self.b + other.b)

    def __sub__(self, other: QSqrt2 | Fraction | int) -> QSqrt2:
        if not isinstance(other, QSqrt2):
            other = QSqrt2(other)
        return QSqrt2(self.a - other.a, self.b - other.b)

    def __neg__(self) -> QSqrt2:
        return QSqrt2(-self.a, -self.b)

    def __mul__(self, other: QSqrt2 | Fraction | int) -> QSqrt2:
        if not isinstance(other, QSqrt2):
            other = QSqrt2(other)
        return QSqrt2(
            self.a * other.a + 2 * self.b * other.b,
            self.a * other.b + self.b * other.a,
        )

    def __truediv__(self, other: Fraction | int) -> QSqrt2:
        f = other if isinstance(other, Fraction) else Fraction(other)
        return QSqrt2(self.a / f, self.b / f)

    def is_zero(self) -> bool:
        return self.a == 0 and self.b == 0

    def sign(self) -> int:
        """Exact sign (-1, 0, +1) of a + b*sqrt(2) using integer comparison."""
        a, b = self.a, self.b
        if a == 0 and b == 0:
            return 0
        if a >= 0 and b >= 0:
            return 1
        if a <= 0 and b <= 0:
            return -1
        # Opposite signs: compare a^2 vs 2*b^2
        lhs = a * a
        rhs = 2 * b * b
        if lhs == rhs:
            return 0
        if a > 0:
            return 1 if lhs > rhs else -1
        return -1 if lhs > rhs else 1

    def abs(self) -> QSqrt2:
        return self if self.sign() >= 0 else -self

    def __ge__(self, other: QSqrt2 | Fraction | int) -> bool:
        return (self - other).sign() >= 0

    def __eq__(self, other: object) -> bool:
        if isinstance(other, QSqrt2):
            return self.a == other.a and self.b == other.b
        if isinstance(other, (int, Fraction)):
            return self.a == other and self.b == 0
        return False

    def to_float(self) -> float:
        return float(self.a) + float(self.b) * (2.0 ** 0.5)


Vec3 = Tuple[QSqrt2, QSqrt2, QSqrt2]
Mat3 = Tuple[Vec3, Vec3, Vec3]  # stored as 3 column vectors (basis axes of cube)


def v_add(u: Vec3, v: Vec3) -> Vec3:
    return (u[0] + v[0], u[1] + v[1], u[2] + v[2])


def v_sub(u: Vec3, v: Vec3) -> Vec3:
    return (u[0] - v[0], u[1] - v[1], u[2] - v[2])


def v_dot(u: Vec3, v: Vec3) -> QSqrt2:
    return u[0] * v[0] + u[1] * v[1] + u[2] * v[2]


def v_cross(u: Vec3, v: Vec3) -> Vec3:
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def v_is_zero(u: Vec3) -> bool:
    return u[0].is_zero() and u[1].is_zero() and u[2].is_zero()


def mat_vec(M: Mat3, v: Vec3) -> Vec3:
    """Multiply 3x3 matrix (given by columns M[0], M[1], M[2]) by vector v."""
    return (
        M[0][0] * v[0] + M[1][0] * v[1] + M[2][0] * v[2],
        M[0][1] * v[0] + M[1][1] * v[1] + M[2][1] * v[2],
        M[0][2] * v[0] + M[1][2] * v[1] + M[2][2] * v[2],
    )


def mat_mul(A: Mat3, B: Mat3) -> Mat3:
    return (mat_vec(A, B[0]), mat_vec(A, B[1]), mat_vec(A, B[2]))


def check_orthonormal(R: Mat3) -> bool:
    one = QSqrt2(1)
    zero = QSqrt2(0)
    for i in range(3):
        for j in range(3):
            expected = one if i == j else zero
            if v_dot(R[i], R[j]) != expected:
                return False
    return True


def sat_separated_15_axis(c1: Vec3, R1: Mat3, c2: Vec3, R2: Mat3) -> bool:
    """
    Exact 15-axis Separating Axis Theorem (SAT) test for two unit cubes
    centered at c1, c2 with orthonormal column bases R1, R2 in Q(sqrt(2)).
    Tests 3 face normals of cube 1 + 3 face normals of cube 2 + 9 edge cross products.
    Returns True iff the two closed unit cubes have disjoint interiors.
    """
    d = v_sub(c2, c1)
    axes: List[Vec3] = [R1[0], R1[1], R1[2], R2[0], R2[1], R2[2]]
    for i in range(3):
        for j in range(3):
            cr = v_cross(R1[i], R2[j])
            if not v_is_zero(cr):
                axes.append(cr)

    half = Fraction(1, 2)
    for ax in axes:
        dist = v_dot(d, ax).abs()
        r1 = (v_dot(R1[0], ax).abs() + v_dot(R1[1], ax).abs() + v_dot(R1[2], ax).abs()) * half
        r2 = (v_dot(R2[0], ax).abs() + v_dot(R2[1], ax).abs() + v_dot(R2[2], ax).abs()) * half
        if (dist - (r1 + r2)).sign() >= 0:
            return True
    return False


def build_35_cube_packing() -> Tuple[QSqrt2, List[Tuple[Mat3, Vec3]]]:
    """Construct the exact n = 35 unit-cube packing in s = 3 + 2*sqrt(2)/3."""
    z = QSqrt2(0)
    one = QSqrt2(1)
    h = QSqrt2(0, Fraction(1, 2))  # sqrt(2)/2
    s = QSqrt2(3, Fraction(2, 3))  # 3 + 2*sqrt(2)/3
    W = s - one

    I3: Mat3 = ((one, z, z), (z, one, z), (z, z, one))
    Rz: Mat3 = ((h, h, z), (-h, h, z), (z, z, one))
    Ry: Mat3 = ((h, z, h), (z, one, z), (-h, z, h))
    rot90: Mat3 = ((z, one, z), (-one, z, z), (z, z, one))

    f = lambda num, den=1: QSqrt2(Fraction(num, den))

    layer_2d: List[Tuple[Mat3, Tuple[QSqrt2, QSqrt2]]] = [
        (I3, (f(1, 2), f(1, 2))),
        (I3, (f(1, 2), s - f(1, 2))),
        (I3, (f(3, 2), s - f(1, 2))),
        (I3, (s - f(1, 2), s - f(1, 2))),
        (I3, (s - f(1, 2), s - f(3, 2))),
        (I3, (s - f(1, 2), f(1, 2))),
        (Rz, (f(101, 50), h)),
        (Rz, (f(101, 50) - h, h * 2)),
        (Rz, (h, s - one - h)),
        (Rz, (f(67, 25), f(37, 25))),
        (Rz, (f(11, 5), f(243, 100))),
    ]

    cubes: List[Tuple[Mat3, Vec3]] = [
        (R, (cx, cy, cz))
        for cz in (f(1, 2), f(3, 2))
        for R, (cx, cy) in layer_2d
    ]

    arm1: List[Tuple[Mat3, Vec3]] = [
        (I3, (f(1, 2), f(1, 2), f(5, 2))),
        (I3, (W - f(1, 2), f(1, 2), f(5, 2))),
        (Ry, (W / 2, f(1, 2), s - h)),
    ]

    center_xy: Vec3 = (s / 2, s / 2, z)
    Rk = I3
    for _ in range(4):
        for R, c in arm1:
            new_R = mat_mul(Rk, R)
            new_c = v_add(mat_vec(Rk, v_sub(c, center_xy)), center_xy)
            cubes.append((new_R, new_c))
        Rk = mat_mul(rot90, Rk)

    cubes.append((I3, (f(3, 2), f(3, 2), f(5, 2))))
    return s, cubes


def verify_packing(s: QSqrt2, cubes: Sequence[Tuple[Mat3, Vec3]]) -> Tuple[int, int]:
    """
    Verify:
      1. Every rotation matrix R satisfies R^T R = I exactly in Q(sqrt(2)).
      2. All 8 vertices of every cube lie within [0, s]^3 exactly in Q(sqrt(2)).
      3. Every pair (i, j) passes exact 15-axis SAT separation.
    """
    n = len(cubes)
    zero = QSqrt2(0)
    half = QSqrt2(Fraction(1, 2))
    nhalf = QSqrt2(Fraction(-1, 2))

    for idx, (R, c) in enumerate(cubes):
        if not check_orthonormal(R):
            raise AssertionError(f"Cube {idx} rotation matrix is not orthonormal in Q(sqrt(2))")
        for sx in (nhalf, half):
            for sy in (nhalf, half):
                for sz in (nhalf, half):
                    v = v_add(c, mat_vec(R, (sx, sy, sz)))
                    for coord in v:
                        if not (coord >= zero and s >= coord):
                            raise AssertionError(f"Cube {idx} vertex escapes [0, s]^3")

    pairs = 0
    for i in range(n):
        R1, c1 = cubes[i]
        for j in range(i + 1, n):
            R2, c2 = cubes[j]
            pairs += 1
            if not sat_separated_15_axis(c1, R1, c2, R2):
                raise AssertionError(f"Exact 15-axis SAT overlap detected between cubes {i} and {j}")
    return n, pairs


def main() -> None:
    t0 = time.perf_counter()
    s, cubes = build_35_cube_packing()
    n, pairs = verify_packing(s, cubes)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    print(
        f"[Exact Q(sqrt(2)) 15-Axis SAT] PASS | n={n} unit cubes | "
        f"s = 3 + 2*sqrt(2)/3 = {s.to_float():.12f} < 4 | "
        f"0 overlaps across {pairs} pairs | time={elapsed_ms:.1f} ms"
    )


if __name__ == "__main__":
    main()
