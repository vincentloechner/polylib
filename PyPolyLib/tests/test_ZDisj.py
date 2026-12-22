"""
test_ZDisj.py — Build the disjoint union (a-b) and check that each LBL in this
list is not included in any other.

Usage:
    python3 test_ZDisj.py
"""
from pypolylib import LBL

DEBUG = False

# Compute diff = a-b, then check if the disjoint union of diff is equal to
# diff, if the disjoint parts are part of diff, and if the disjoint parts
# are disjoint from each other.
def test_func(a, b):
  diff  = a - b
  u     = diff.disjoint()
  ul    = u.sLBL_list()
  if DEBUG:
    print(f"\ndiff = {diff}\nu = {u}\n ul = {ul}")
    print(f"Number of LBLs in disjoint union: {len(ul)}")

  assert diff == u

  # 1. No spurious empty disjuncts when diff is non-empty
  if diff:
    assert all(part for part in ul), f"Spurious empty disjunct in {ul}"

  # 2. Pairwise disjointness & inclusion in diff
  for i in range(len(ul)):
    assert ul[i] in diff
    for j in range(i):
      assert not (ul[i] * ul[j]), \
        f"lbl[{i}]\n  {ul[i]}\n intersects lbl[{j}]\n  {ul[j]}"


# list of (name:str, a:lbl, b:lbl)
tests = [
  ("demo",
    LBL("{(i,j) | 0 <= i <= 6, 0 <= j <= 8}"),
    LBL("{(2i, 2i+j) | 1 <= i <= 5, 1 <= j <= i}"),
  ),

  ("ZDiff1",
    LBL("{(i, j) | 1 <= i <= 10, 1 <= j <= 10}"),
    LBL("{(i, j) | 5 <= i <= 15, 5 <= j <= 15}")),

  ("ZDiff3",
    LBL("{(i, j) | 1 <= i <= 20, 1 <= j <= 20}"),
    LBL("{(i, j) | 10 <= i <= 30, 10 <= j <= 30}")),

  ("ZDiffInter6a",
    LBL("{(i, j)  | 1 <= i <= 20, 1 <= j <= 20}"),
    LBL("{(2i, j) | 1 <= i <= 50, j = 10}")),

  ("ZDiff11b",
    LBL("{(2i, 5j, 52i+27j+66k) | -50 <= i <= 50, -50 <= j <= 50, -50 <= k <= 50}"),
    LBL("{(i, j, k) | i>=0, i <= 10j, 9j <= i, j+4i <= 4k, 3k <= j+3i}")),

  ("ZDiff11c",
    LBL("{(2i, 5j, 52i+27j+66k) | -50 <= i <= 50, -50 <= j <= 50, -50 <= k <= 50}"),
    LBL("{(i, j, k) | -200 <= i <= 200, -200 <= j <= 200, -200 <= k <= 200}")),

  # # very complex one! (timeout)
  # ("ZDiff11e",
  #   LBL("{(2i, 5j, 52i+27j+66k) | -50 <= i <= 50, -50 <= j <= 50, -50 <= k <= 50}"),
  #   LBL("{(2i, 2j+3, k) | -200 <= i <= 200, -200 <= j <= 200, -200 <= k <= 200}")),
  # reduce i
  ("ZDiff11e_small",
    LBL("{(2i, 5j, 52i+27j+66k) | -5 <= i <= 5, -50 <= j <= 50, -50 <= k <= 50}"),
    LBL("{(2i, 2j+3, k) | -5 <= i <= 5, -200 <= j <= 200, -200 <= k <= 200}")),

  ("ZDiff11e_2D",
    LBL("{(2i, 5j) | -50 <= i <= 50, -50 <= j <= 50}"),
    LBL("{(2i, 2j+3) | -200 <= i <= 200, -200 <= j <= 200}")),

  # # very complex one! (timeout)
  # ("ZDiff_LatDiff7",
  #   LBL("{(i, 7j, k) | -50 <= i <= 50, -50 <= j <= 50, -50 <= k <= 50}"),
  #   LBL("{(3i+1, i+7j+3, i+2j+4k+1) | -50 <= i <= 50, -50 <= j <= 50, -50 <= k <= 50}")),
  ("ZDiff_LatDiff7_small",
    LBL("{(i, 7j, k) | -10 <= i <= 10, -50 <= j <= 50, -50 <= k <= 50}"),
    LBL("{(3i+1, i+7j+3, i+2j+4k+1) | -4 <= i <= 4, -50 <= j <= 50, -50 <= k <= 50}")),

  # # very complex one! (timeout)
  # ("ZDiff_LatDiff10",
  #   LBL("{(i, 5, k) | 0 <= i <= 20,  0 <= k <= 100}"),
  #   LBL("{(2i, 5i+5, 13i+33k+27) | 0 <= i <= 10, -1 <= k <= 5}")),

  ### More tests
  # 1. Overlapping union minus empty -> forces disjoint() to split actual overlaps!
  ("overlapping_union",
    LBL("{(i, j) | 0 <= i <= 10, 0 <= j <= 10}") +
    LBL("{(i, j) | 5 <= i <= 15, 5 <= j <= 15}") +
    LBL("{(i, j) | 3 <= i <= 12, 0 <= j <= 20}"),
    LBL("{(i, j) | 1 < 0}")),

  # 2. One disjunct completely contained inside another (absorption test)
  ("nested_absorption",
    LBL("{(i, j) | 0 <= i <= 20, 0 <= j <= 20}") +
    LBL("{(2i, 2j) | 2 <= i <= 6, 2 <= j <= 6}"),
    LBL("{(i, j) | 1 < 0}")),

  # 3. Identical disjuncts repeated (A + A) -> must collapse to single disjunct
  ("duplicate_disjuncts",
    LBL("{(2i, 3j) | 0 <= i <= 10, 0 <= j <= 10}") +
    LBL("{(2i, 3j) | 0 <= i <= 10, 0 <= j <= 10}"),
    LBL("{(i, j) | 1 < 0}")),

  # Overlapping grids: (2i, j) ∪ (3i, j) overlap along (6i, j)
  ("interleaved_lattices",
    LBL("{(2i, j) | 0 <= i <= 15, 0 <= j <= 10}") +
    LBL("{(3i, j) | 0 <= i <= 10, 0 <= j <= 10}"),
    LBL("{(i, j) | 1 < 0}")),

  # Complementary parity grids (already disjoint, should stay 2 clean pieces)
  ("complementary_parity",
    LBL("{(2i, j) | 0 <= i <= 10, 0 <= j <= 10}") +
    LBL("{(2i+1, j) | 0 <= i <= 10, 0 <= j <= 10}"),
    LBL("{(i, j) | 1 < 0}")),

  # Unbounded quadrant minus inner box -> L-shaped unbounded union
  ("unbounded_L",
    LBL("{(i, j) | i >= 0, j >= 0}"),
    LBL("{(i, j) | 0 <= i <= 5, 0 <= j <= 5}")),

  # Two overlapping unbounded half-spaces
  ("unbounded_half_spaces",
    LBL("{(i, j) | i >= 0}") + LBL("{(i, j) | j >= 0}"),
    LBL("{(i, j) | 1 < 0}")),

  # Empty result (a - a)
  ("empty_result",
    LBL("{(2i, j) | 0 <= i <= 10, 0 <= j <= 10}"),
    LBL("{(2i, j) | 0 <= i <= 10, 0 <= j <= 10}")),

  # 0D universe and 0D empty
  ("0d",
    LBL("{() | }") + LBL("{() | }"),
    LBL("{() | 1 < 0}")),

]


from do_tests import do_tests

do_tests(tests, test_func)

