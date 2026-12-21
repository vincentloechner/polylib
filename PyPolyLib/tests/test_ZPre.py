"""
test_ZPre.py — test preimage of LBLs: image(preimage(a)) in a

Check that f(f^{-1}(a)) ⊆ a and f⁻¹(f(f⁻¹(a))) == f⁻¹(a) for some f and a's
"""

from pypolylib import LBL, Transfo


def preimage_test_func(a, f):
    """test function: check that f(f^{-1}(a)) ⊆ a and f⁻¹(f(f⁻¹(a))) == f⁻¹(a)"""
    pre = a.preimage(f)
    img = pre.image(f)

    # 1. Soundness: f(f⁻¹(a)) ⊆ a
    assert img in a, "image(preimage(a)) not included in a"

    # 2. Completeness (prevents trivial empty preimages): f(f⁻¹(a)) == a ∩ f(Universe)
    # Build the universe of f's input dimension (e.g., LBL("{(i, j) | }") or f.domain_universe())
    in_vars = ", ".join(f"x{k}" for k in range(f.in_dim))
    univ = LBL(f"{{({in_vars}) | }}")
    assert img == (a * univ.image(f)), "preimage missed valid pre-images in domain"

    # 3. Preimage-image idempotence: f⁻¹(f(f⁻¹(a))) == f⁻¹(a)
    assert img.preimage(f) == pre, "f⁻¹(f(f⁻¹(a))) != f⁻¹(a)"


# image(preimage(a)) ⊆ a
preimage_tests = [
    ("ZPre1_invertible",
     LBL("{(i, j) | 1 <= i <= 50, 1 <= j <= 50}"),
     Transfo("(i, j -> 2i, 3j)")),

    ("ZPre1_flatten",
     LBL("{(i, j) | 1 <= i <= 50, 1 <= j <= 50}"),
     Transfo("(i -> i, i)")),

    ("ZPre1_extend",
     LBL("{(i, j) | 1 <= i <= 50, 1 <= j <= 50}"),
     Transfo("(i, j, k -> i, j)")),

    ### More tests:
    # f only hits even coordinates (2i, 2j), while a only contains odd coordinates (2i+1, 2j+1)
    ("lattice_miss_empty",
     LBL("{(2i+1, 2j+1) | 0 <= i <= 10, 0 <= j <= 10}"),
     Transfo("(i, j -> 2i, 2j)")),

    # Sub-lattice shifted out of phase: f(i) = 3i + 1 never hits multiples of 3
    ("modular_miss",
     LBL("{(3i) | -20 <= i <= 20}"),
     Transfo("(i -> 3i + 1)")),

    # Coupled variables: 3i + 5j lands in [10, 20] (infinite solutions in Z^2!)
    ("diophantine_coupled",
     LBL("{(k) | 10 <= k <= 20}"),
     Transfo("(i, j -> 3i + 5j)")),

    # Intersection of two non-trivial lattices: f(i, j) = (2i + 1, 3j) meets {(3u, 2v + 1)}
    ("coprime_lattices",
     LBL("{(3i, 2j + 1) | -15 <= i <= 15, -15 <= j <= 15}"),
     Transfo("(i, j -> 2i + 1, 3j)")),

    # Box completely off the diagonal i == j -> preimage must be empty
    ("off_diagonal_empty",
     LBL("{(i, j) | 1 <= i <= 10, 20 <= j <= 30}"),
     Transfo("(i -> i, i)")),

    # Target is a 1D diagonal segment inside 2D, pulled back along a 2D -> 2D rank-1 map
    ("1d_target_in_2d",
     LBL("{(i, 2i) | -10 <= i <= 10}"),
     Transfo("(i, j -> i + j, 2i + 2j)")),

    # Union of two boxes (one hitting the lattice, one missing it completely)
    ("union_partial_hit",
     LBL("{(2i, 2j) | 0 <= i <= 5, 0 <= j <= 5}") +
     LBL("{(2i+1, 2j+1) | 0 <= i <= 5, 0 <= j <= 5}"),
     Transfo("(i, j -> 2i, 2j)")),

    # Empty input LBL
    ("empty",
     LBL("{(i, j) | 1 < 0}"),
     Transfo("(i, j -> 2i, 3j)")),

    # 0D codomain preimage (exercises your recent C fix in DomainAddConstraints!)
    ("to_0d",
     LBL("{() | }"),
     Transfo("(i, j -> )")),

    ("bignum",
     LBL("{(i, j) | 0 <= i <= 10000000000000000000, 0 <= j <= 10000000000000000000}"),
     Transfo("(i, j -> 1000000000000000000i, 2000000000000000000j)")),
]



from do_tests import do_tests

do_tests(preimage_tests, preimage_test_func)
