"""
test_ZImage.py — test image and preimage of LBLs

Usage:
    python3 test_ZImage.py
"""
from pypolylib import LBL, Transfo


def image_test_func(a, f):
    """Test function: check that a ⊆ f⁻¹(f(a)) and that f(f⁻¹(f(a))) == f(a)
    """
    img = a.image(f)
    pre = img.preimage(f)
    assert a in pre, "a ⊆ f⁻¹(f(a)) is False!"

    # 2. Image-preimage idempotence: f(f⁻¹(f(a))) == f(a)
    # Can catch subtle bugs where preimage() introduces spurious points that
    # map outside img
    img2 = pre.image(f)
    assert img == img2, "f(f⁻¹(f(a))) != f(a)"


# (name, a:lbl, f:transfo)
image_tests = [
    ("ZImage1",
     LBL("{(2i, 2i+j) | 1 <= i <= 10, 1 <= j <= 10}"),
     Transfo("(i, j -> 3i+1, 2i+5j)")),

    ("ZImage2",
     LBL("{(i, j) | 1 <= i <= 10, 1 <= j <= 10}"),
     Transfo("(i, j -> 2i+1, i+3j)")),

    ("ZImage3",
     LBL("{(i, j) | 0 <= i <= 20, 0 <= j <= 20}"),
     Transfo("(i, j -> i+j, i-j)")),

    ("ZImPre1_roundtrip",
     LBL("{(i, j) | 1 <= i <= 10, 1 <= j <= 10}"),
     Transfo("(i, j -> i+1, j+1)")),

    ("ZImPre_flatten",
     LBL("{(i, j) | 1 <= i <= 10, 1 <= j <= 10}"),
     Transfo("(i, j -> i)")),

    ("ZImPre_flatten_pointy",
     LBL("{(i, j) | 0 <= i <= 100, 10i <= 50j <= 15i}"),
     Transfo("(i, j -> i)")),

    ("ZImPre_extend_dim",
     LBL("{(i, j) | 1 <= i <= 10, 1 <= j <= 10}"),
     Transfo("(i, j -> i, j, i+j)")),

    ### More tests:
    # Periodic gaps when projecting: 3j <= i <= 3j + 1 leaves out i = 2, 5, 8, ...
    ("periodic_gaps",
     LBL("{(i, j) | 0 <= j <= 5, 3j <= i <= 3j + 1}"),
     Transfo("(i, j -> i)")),

    # Skewed lattice projection onto 1D: gcd(6, 10) = 2 -> image must have stride 2!
    ("gcd_stride",
     LBL("{(i, j) | 0 <= i <= 10, 0 <= j <= 10}"),
     Transfo("(i, j -> 6i + 10j)")),

    # 3D -> 3D rank-2 projection onto a tilted plane (tests non-invertible square matrix!)
    ("3d_rank2",
     LBL("{(i, j, k) | 0 <= i <= 5, 0 <= j <= 5, 0 <= k <= 5}"),
     Transfo("(i, j, k -> i + j, j + k, i + 2j + k)")),

    # 3D -> 2D rank-1 projection onto a line in 2D
    ("3d_to_2d_rank1",
     LBL("{(2i, 3j, 5k) | 0 <= i <= 4, 0 <= j <= 4, 0 <= k <= 4}"),
     Transfo("(i, j, k -> i + j + k, 2i + 2j + 2k)")),

    # Unbounded quadrant rotated/sheared
    ("unbounded_cone",
     LBL("{(2i, 3j) | i >= 0, j >= 0}"),
     Transfo("(i, j -> i + j, i - 2j)")),

    # Unbounded stripe flattened along its infinite direction (infinite 2D -> finite 1D!)
    ("infinite_to_finite",
     LBL("{(i, j) | 0 <= i <= 5}"),  # j is completely unbounded!
     Transfo("(i, j -> 2i + 1)")),

    # Unbounded line in 2D projected perpendicular to itself -> collapses to a single 1D point!
    ("line_to_point",
     LBL("{(i, i) | }"),             # infinite diagonal line
     Transfo("(i, j -> i - j)")),

    # Multi-disjunct union where two separate disjuncts collide in the image
    ("union_collision",
     LBL("{(2i, j) | 0 <= i <= 5, 0 <= j <= 5}") +
     LBL("{(2i+1, j) | 0 <= i <= 5, 0 <= j <= 5}"),
     Transfo("(i, j -> i + j)")),

    # Empty LBL and 0D LBL
    ("empty",
     LBL("{(i, j) | 1 < 0}"),
     Transfo("(i, j -> 3i+1, 2i+5j)")),

    ("0d_roundtrip",
     LBL("{() | }"),
     Transfo("( -> 7, -3)")),

    ("bignum",
     LBL("{(i, j) | -5 <= i <= 5, -5 <= j <= 5}"),
     Transfo("(i, j -> 1000000000000000000i + 1, 2000000000000000000j - 1)")),

]



from do_tests import do_tests

do_tests(image_tests, image_test_func)
