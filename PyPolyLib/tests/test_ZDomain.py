"""
test_ZDomain.py — Check if zdomain(a) == a for several example LBLs.
"""
from pypolylib import LBL


# check if a == zdomain(a)
def test_func(a):
    b = a.zdomain()
    # equivalent to a == b, with more precise output:
    assert a.included(b), "a not included in zdomain(a)"
    assert b.included(a), "zdomain(a) not included in a"

    # Idempotence:
    # calling zdomain() on an already-eliminated Z-domain must be stable
    c = b.zdomain()
    assert b.included(c) and c.included(b), "zdomain() is not idempotent"

    # Verify no existential variables remain in the output
    for part in b.sLBL_list():
        assert part._lbl.Lat.nb_existential() == 0

# call this function if a test fails:
def fail_func(a):
    print(f"a = {a}")
    print(f"a.zdomain() = {a.zdomain()}")


# list of (name:str, a:lbl)
tests = [
    ("empty",
     LBL("{(i) | 1<0}")),

    ("ZDomain2b",
     LBL("{(i) | 0 <= i, 30j >= i, 29j <= i}")),

    ("ZDomain3",
     LBL("{(i) | 0 <= i <= 10, 3j >= i, 2j <= i}")),

    ("ZDomain4",
     LBL("{(i) | 0 <= i <= 100, 3j >= i, 10j <= 5i-1, 11i <= 20j + 100}")),

    ("ZDomain6",
     LBL("{(2i, 8i+11j) | 24i+44j-k+40>=0, -18i-33j+k-30>=0, -18i-33j+k-30>=0, 24i+44j-l+40>=0, -i+5l>=0, 2i-9l>=0, 2i-9k>=0, -i+5k>=0, i>=51}")),

    ("ZDomain10",
     LBL("{(i, j) | i>=101,  3i-3j+k>=0, -4i+4j-k>=0, -i+10k>=0, i-9k>=0}")),

    # from Pugh91 (the Omega test nightmare)
    ("ZDomain12",
     LBL("{(i, j) | 11i+13j>=27, 11i+13j<=45, 7i-9j+10>=0, -7i+9j+4>=0}")),

    ("ZDomain from ImFlatten",
     LBL("{(i, j) | 3i-10k >= 0, i <= 100, -i+5k >= 0}")),

    ### More tests:
    # Existential version of Pugh91: j is eliminated, leaving only 1D i with
    # discrete gaps/empty set
    ("omega_proj",
     LBL("{(i) | 11i+13j>=27, 11i+13j<=45, 7i-9j+10>=0, -7i+9j+4>=0}")),

    # Pure congruence / parity existential (no inequality gap, only
    # divisibility!)
    ("even_odd_contradiction",
     LBL("{(i) | i = 2k, i = 2l + 1}")),

    # Diophantine gcd condition: exists k, l in Z s.t. i = 6k + 10l  <=>  i
    # is even
    ("gcd_existential",
     LBL("{(i) | 0 <= i <= 20, i = 6k + 10l}")),

    # k has only a lower bound; any i >= 0 has infinitely many valid k >= i
    ("unbounded_existential",
     LBL("{(i) | 0 <= i <= 10, k >= i}")),

    # Free existential variable k coupled only by congruence: i + 3k >= 5
    ("free_exist_stride",
     LBL("{(i) | -5 <= i <= 10, i = 3k + 1}")),

    # Union of two LBLs, each with its own existential variable
    ("union",
     LBL("{(i) | 0 <= i <= 10, i = 2k}") +
     LBL("{(i) | 0 <= i <= 10, i = 3k}")),

    # 0D decision problem (pure sentence: exists k in Z s.t.
    # 2 <= 3k <= 4 -> true; 1 <= 3k <= 2 -> false)
    ("0d_true",
     LBL("{() | 2 <= 3k <= 4}")),
    ("0d_false",
     LBL("{() | 1 <= 3k <= 2}")),

    ("bignum_existential",
     LBL("{(i) | 20000000000000000000 <= 2k <= 20000000000000000004, i = k}")),
]


from do_tests import do_tests

do_tests(tests, test_func, fail_func)


# # pretty long ones below, not tested by default:
# long_tests = [
#     # this one is from Rui-Juan Jing, Marc Moreno Maza, et al.,
#     # Quantifier Elimination Over the Integers
#     # https://dl.acm.org/doi/pdf/10.1145/3747199.3747580
#     ("ZDomain13",
#      LBL("{(x1, x2) | -98877x1 - 189663x2 - 1798x3 <= 705915, -10109x1 - 5958x2 - 14601x3 <= 31333, -5405x1 + 4965x2 + 3870x3 <= 4303504, 729x1 - 117x2 + 350x3 <= 4561, 677x1 + 465x2 - 540x3 <= 3489}")),

#     ("ZDomain11",
#      LBL("{(2i, 0, 52i+66j) | 198k <= -150i+j, 264k >= -200i+j, 9j <= 2i, 5j >= i, i <= 1000}")),
# ]
#
# Can run those longer ones (comment out the previous call to do_test())
# but the default 1 minute timeout in run_all_tests.py is likely to expire
# do_tests(tests + long_tests, test_func, fail_func)
