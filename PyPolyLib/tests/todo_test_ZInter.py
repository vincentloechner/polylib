"""
test_ZInter.py — Check intersection laws and exact point sets for pairs (a, b).

Usage:
    python3 test_ZInter.py
"""

from pypolylib import LBL


def test_func(a, b):
    ab = a * b
    ba = b * a

    # Commutativity, idempotence, and subset bounds
    assert ab == ba, "intersection is not commutative"
    assert ab * ab == ab, "intersection is not idempotent"
    assert ab in a, "a * b not included in a"
    assert ab in b, "a * b not included in b"

    # Ground-truth check when both inputs are bounded
    try:
        expected = set(a) & set(b)
    except ValueError:
        return
    assert set(ab) == expected, "point set mismatch on a * b"


tests = [
    # Chinese Remainder Theorem: x = 1 (mod 2) and x = 2 (mod 3) => x = 5 (mod 6)
    (
        "ZInter_crt",
        LBL("{(2i + 1, j) | 0 <= i <= 20, 0 <= j <= 5}"),
        LBL("{(3i + 2, j) | 0 <= i <= 15, 0 <= j <= 5}"),
    ),
    # Overlapping boxes, disjoint parity lattices -> empty
    (
        "ZInter_parity_empty",
        LBL("{(2i, j) | 0 <= i <= 10, 0 <= j <= 10}"),
        LBL("{(2i + 1, j) | 0 <= i <= 10, 0 <= j <= 10}"),
    ),
    # Skewed non-diagonal 2D lattices exercising HNF column operations
    (
        "ZInter_skewed_2d",
        LBL("{(2i + j, i + 3j) | -5 <= i <= 5, -5 <= j <= 5}"),
        LBL("{(i - j, 2i + j) | -5 <= i <= 5, -5 <= j <= 5}"),
    ),
    # Existential variables with the same name `k` on both sides
    (
        "ZInter_shared_existential_name",
        LBL("{(i) | 0 <= i <= 20, i = 2k}"),
        LBL("{(i) | 0 <= i <= 20, i = 3k}"),
    ),
    # Unbounded non-parallel lines meeting at a single point (2, 2)
    (
        "ZInter_unbounded_lines_point",
        LBL("{(i, i) | }"),
        LBL("{(i, 4 - i) | }"),
    ),
    # Parallel offset unbounded lines -> empty
    (
        "ZInter_parallel_lines_empty",
        LBL("{(i, i) | }"),
        LBL("{(i, i + 1) | }"),
    ),
]


from do_tests import do_tests

do_tests(tests, test_func)
