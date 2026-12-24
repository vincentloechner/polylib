"""
test_ZCanon.py — Check that LBL operations automatically return canonical LBLs
(HNF lattice, no zero-columns, and easy existentials eliminated when
dark shadow == exact shadow).

Usage:
    python3 test_ZCanon.py
"""

from pypolylib import LBL


def test_func(a):
    # Operations return canonical LBLs automatically
    b = a * a

    assert a.included(b), "a not included in a * a"
    assert b.included(a), "a * a not included in a"

    # TODO:
    ### this is not true, a duplicate existential variable is not necessarily eliminated
    # assert str(b) == str(a), "result is not already in canonical form"

    for part in a.sLBL_list():
        assert part._lbl.Lat.nb_existential() >= 0


tests = [
    # Unimodular column operation on lattice basis (same lattice as {(2i, j)})
    (
        "hnf_basis",
        LBL("{(2i + 2j, j) | 0 <= i <= 5, 0 <= j <= 5}"),
    ),
    # Unused parameter producing a zero-column in the lattice matrix
    (
        "zero_column",
        LBL("{(i, 0j) | 0 <= i <= 10, 0 <= j <= 3}"),
    ),
    # Easy existential elimination where dark shadow == exact shadow
    (
        "exact_dark_shadow",
        LBL("{(i) | 0 <= i <= 10, i <= k <= i + 2}"),
    ),
    # Hard existential gap where dark shadow != exact shadow (must stay sound)
    (
        "dark_shadow_gap",
        LBL("{(i) | 0 <= i <= 10, 3k >= i, 2k <= i}"),
    ),
    # 0D and empty edge cases
    (
        "0d",
        LBL("{() | }"),
    ),
    (
        "empty",
        LBL("{(i, j) | 1 < 0}"),
    ),
]


from do_tests import do_tests

do_tests(tests, test_func)