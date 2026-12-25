"""
test_ZCanon.py — Check that LBL operations automatically return canonical LBLs
(HNF lattice, no zero-columns, and easy existentials eliminated when
dark shadow == exact shadow).

Usage:
    python3 test_ZCanon.py
"""

import re

from pypolylib import LBL


def _signature(lbl):
    """
    Order-independent signature parsed purely from str(lbl):
    for each disjunct '{expr | c1, c2, ...}', return
    (normalized_expr, frozenset_of_constraints).
    """
    disjuncts = []
    for body in re.findall(r"\{([^{}]+)\}", str(lbl)):
        if "|" in body:
            lhs, rhs = body.split("|", 1)
        else:
            lhs, rhs = body, ""
        expr = " ".join(lhs.split())
        cons = frozenset(
            " ".join(c.split())
            for c in rhs.split(",")
            if c.strip()
        )
        disjuncts.append((expr, cons))
    return frozenset(disjuncts)


def test_func(a, expected):

    b = a * a

    assert a.included(b), "a not included in a * a"
    assert b.included(a), "a * a not included in a"
    assert a.included(expected), (
        f"a not included in expected\na={a}\nexpected={expected}"
    )
    assert expected.included(a), "expected not included in a"

    ### this is not true, polylib core constraints order might not be preserved
    # assert str(b) == str(a), f"result is not already in canonical form\na={a}\nb={b}"
    # this is why we need to parse them like that:
    assert _signature(b) == _signature(a), (
        f"a * a did not stay canonical:\n  a:     {a}\n  a * a: {b}"
    )

    if a.is_bounded():
        assert set(a) == set(expected), "point set mismatch against expected"
        assert set(b) == set(expected), "point set mismatch on a * a"


tests = [
    # Unimodular column operation on lattice basis (same lattice as {(2i, j)})
    (
        "hnf_basis",
        LBL("{(2i + 2j, j) | 0 <= i <= 5, 0 <= j <= 5}"),
        LBL("{(2i, j) | j <= 5, i-j >= 0, -i+j + 5 >= 0, j >= 0}"),
    ),
    # Unused parameter producing a zero-column in the lattice matrix
    (
        "zero_column",
        LBL("{(i, 0j) | 0 <= i <= 10, 0 <= j <= 3}"),
        LBL("{(i, 0) | 0 <= i <= 10}"),
    ),
    # Easy existential elimination where dark shadow == exact shadow
    (
        "exact_dark_shadow",
        LBL("{(i) | 0 <= i <= 10, i <= k <= i + 2}"),
        LBL("{(i) | 0 <= i <= 10}"),
    ),
    # Hard existential gap where dark shadow != exact shadow (must keep 1 existential)
    (
        "dark_shadow_gap",
        LBL("{(i) | 0 <= i <= 10, 3k >= i, 2k <= i}"),
        LBL("{(i) | 0 <= i <= 10, 3k >= i, 2k <= i}"),
    ),
    # Identical duplicate fiber (j = +k): collapses to 1 existential variable
    (
        "dup_exist_identical",
        LBL("{(i) | 0 <= i <= 10, i - 2j >= 0, -i + 3j >= 0, i - 2k >= 0, -i + 3k >= 0}"),
        LBL("{(i) | 0 <= i <= 10, i - 2k >= 0, -i + 3k >= 0}"),
    ),
    # Negated witness (j = -k): collapses to 1 existential variable
    (
        "dup_exist_negated",
        LBL("{(i) | -10 <= i <= 10, i - 2j >= 0, -i + 3j >= 0, i + 2k >= 0, -i - 3k >= 0}"),
        LBL("{(i) | -10 <= i <= 10, i + 2k >= 0, -i - 3k >= 0}"),
    ),
    # Integer-shifted witness (j = k + 1): collapses to 1 existential variable
    (
        "dup_exist_shifted",
        LBL("{(i) | 0 <= i <= 10, i - 2j >= 0, -i + 3j >= 0, i - 2k - 2 >= 0, -i + 3k + 3 >= 0}"),
        LBL("{(i) | 0 <= i <= 10, i - 2k - 2 >= 0, -i + 3k + 3 >= 0}"),
    ),
    # Negated + shifted witness (j = -k + 1): collapses to 1 existential variable
    (
        "dup_exist_neg_shifted",
        LBL("{(i) | -10 <= i <= 10, i - 2j >= 0, -i + 3j >= 0, i + 2k - 2 >= 0, -i - 3k + 3 >= 0}"),
        LBL("{(i) | -10 <= i <= 10, i + 2k - 2 >= 0, -i - 3k + 3 >= 0}"),
    ),
    # Non-integer half-shift (j = k + 1/2): must keep both existential variables
    (
        "dup_exist_nonint_shift",
        LBL("{(i) | 0 <= i <= 10, i - 2j >= 0, -i + 3j >= 0, i - 2k - 1 >= 0, -i + 3k >= 0}"),
        LBL("{(i) | 0 <= i <= 10, i - 2j >= 0, -i + 3j >= 0, i - 2k - 1 >= 0, -i + 3k >= 0}"),
    ),
    # 0D and empty edge cases
    (
        "0d",
        LBL("{() | }"),
        LBL("{() | }"),
    ),
    (
        "empty",
        LBL("{(i, j) | 1 < 0}"),
        LBL("{(_, _) | <empty>}"),
    ),
]


from do_tests import do_tests

do_tests(tests, test_func)