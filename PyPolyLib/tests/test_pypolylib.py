# basic pypolylib tests

import gc

from pypolylib import LBL, PolylibClose, Transfo


def main():
  """--------------------- Universe/empty LBL ----------------------"""
  print("Universe/empty LBL     ", end="", flush=True)

  univ = LBL("{(x, y) | }")
  assert str(univ) == 'LBL("{(i, j) | }")'
  empty = LBL("{(x, y) | 1 < 0}")
  assert str(empty) == 'LBL("{(_, _) | <empty>}")'
  empty2 = LBL("{(x, y) | 1 = x, x = y < i = 0}")
  assert str(empty2) == 'LBL("{(_, _) | <empty>}")'
  print("OK")

  """--------------------- Basic LBL manipulation ---------------------"""
  print("LBL i/o                ", end="", flush=True)
  a = LBL("{(2i, 2i+j) | 1 <= i < 6, 0 < j <= i}")
  b = LBL("{(i,j) | j < 5}")
  assert str(a) == 'LBL("{(2i, j) | 3i-j >= 0, i <= 5, -2i+j - 1 >= 0}")'
  assert str(b) == 'LBL("{(i, j) | j <= 4}")'

  # bignum
  big = LBL("{(i,j) | j < 50000000000000000000000000}")
  assert str(big) == 'LBL("{(i, j) | j <= 49999999999999999999999999}")'

  # negative bignum
  big1 = LBL("{(i, j) | -50000000000000000000000000 <= i, " + \
      "i <= -49999999999999999999999998}")
  assert str(big1) == 'LBL("{(i, j) | i <= -49999999999999999999999998, ' + \
      'i >= -50000000000000000000000000}")'

  # a is part of the universe, and empty is part of a:
  assert a in univ
  assert empty in a

  print("OK")

  # ----- Operations -----
  print("Operations on LBLs     ", end="", flush=True)
  # union
  u = a + b
  assert str(u) == """LBL("{(2i, j) | 3i-j >= 0, i <= 5, -2i+j - 1 >= 0}") + \\
LBL("{(i, j) | j <= 4}")"""
  assert u == b.union(a) == a.union(b)

  # difference
  d = a - b
  assert str(d) == \
    'LBL("{(2i, j) | 3i-j >= 0, i <= 5, -2i+j - 1 >= 0, j >= 5}")'
  assert d == a.difference(b)

  # intersection
  i = a * b
  assert str(i) == 'LBL("{(2i, j) | 3i-j >= 0, -2i+j - 1 >= 0, j <= 4}")'
  assert i == a.intersection(b)

  # diff * inter = {}; diff + inter = a
  assert d * i == empty
  assert d + i == a

  # Z-domain
  assert a.zdomain() == a

  # single contains point test
  assert (2, 3) in a

  # another difference test, checking that the result is simple
  a1 = LBL("{(2i, 2i+j) | 1 <= i <= 5, 1 <= j <= i}")
  b1 = LBL("{(i,j) | 0 <= i <= 6, 0 <= j <= 8}")
  assert str(a1-b1) == \
    'LBL("{(2i, j) | 3i-j >= 0, i <= 5, -2i+j - 1 >= 0, j >= 9}")'

  # single point LBL with negative coordinates
  pt = LBL("{(i, j) | i = -3, j = 7}")
  assert pt - pt == empty

  print("OK")
  """--------------------- Iterate over LBLs ---------------------"""
  print("Iterate over LBLs      ", end="", flush=True)
  assert len(pt) == 1     # single point LBL
  assert bool(pt) is True
  assert (-3, 7) in pt
  assert list(pt) == [(-3, 7)]

  l = u.sLBL_list()       # python list of LBLs (u == a + b)
  assert l[0] == a and l[1] == b

  assert (a)              # LBL to boolean
  assert not empty
  sA = set(a)             # build the (python-)set of points in a
  assert len(sA) == 15
  assert len(a) == 15
  for z in a:
    assert z in sA        # python set inclusion test
    assert z in a         # LBL contains point test
  for z in sA:
    assert z in a         # all points are there

  print("OK")
  """--------------------- Transformations ---------------------"""
  print("LBL transformations    ", end="", flush=True)
  t = Transfo("i, j -> 3i+1, i+j")      # t is a bijection
  assert str(t) == 'Transfo("i, j -> 3i+1, i+j")'
  im_a = a.image(t)                       # im_a = image of a under t
  pre = im_a.preimage(t)                  # preimage of im_a under f
  assert pre == a
  assert str(im_a) == 'LBL("{(6i+1, j) | 5i-j >= 0, i <= 5, -4i+j - 1 >= 0}")'

  # composition of transformations
  t2 = Transfo("i, j -> j, i")
  assert str(t2 * t) == 'Transfo("i, j -> i+j, 3i+1")'

  # invert
  t_inv = t.inverse()
  assert str(t_inv) == 'Transfo("i, j -> i-1, -i+3j+1")'
  assert im_a == t_inv.preimage(a) == a.preimage(t_inv)

  # safe copy
  a_copy = LBL(a)
  assert a == a_copy
  a_copy._lbl = b._lbl
  assert a != a_copy

  # corner case: 0D image/preimage
  t_from_0d = Transfo(" -> 2, 3")
  t_to_0d = Transfo("i, j ->")
  assert str(t_from_0d(LBL("|1>0"))) == 'LBL("{(2, 3) | }")'
  assert str(t_from_0d(LBL("|1>2"))) == 'LBL("{(_, _) | <empty>}")'

  assert str(t_to_0d(LBL("{(2i, 2i+j) | 1 <= i < 6, 0 < j <= i}"))) == 'LBL("{() | }")'
  assert str(t_to_0d(LBL("{(2i, 2i+j) | 1 <= i < 6, 0 < j <= i, 1<0}"))) == 'LBL("{() | <empty>}")'

  assert str(LBL("{(2, 3) | }").preimage(t_from_0d)) == 'LBL("{() | }")'
  assert str(LBL("{(0, 0) | }").preimage(t_from_0d)) == 'LBL("{() | <empty>}")'
  assert str(LBL("{(_, _) | <empty>}").preimage(t_from_0d)) == 'LBL("{() | <empty>}")'

  assert str(LBL("{() | }").preimage(t_to_0d)) == 'LBL("{(i, j) | }")'
  assert str(LBL("{() | <empty>}").preimage(t_to_0d)) == 'LBL("{(_, _) | <empty>}")'

  print("OK")
  """--------------------- Value Errors over LBLs ---------------------"""
  print("Value errors over LBLs ", end="", flush=True)
  # incompatible dimensions
  c = LBL("{(i, j, k) | 0 <= i <=5, 0 <= j <= i, 0 <= k <= i}")
  try: x = a + c; assert False
  except ValueError: pass

  try: x = (1,2) in c; assert False
  except ValueError: pass

  # enumerate unbounded LBL
  try: list(b); assert False
  except ValueError: pass

  # non invertible transformation
  try: Transfo("i, j -> i").inverse(); assert False
  except ValueError: pass

  """--------------------- Parsing errors ---------------------"""
  # parse error
  try: d = LBL("{g4r|o4ge}"); assert False
  except ValueError: pass

  # parse error
  try: d = LBL("{(x y) | x>0}"); assert False
  except ValueError: pass

  # parse error (UTF-8)
  try: d = LBL("{(x)|x≤2}"); assert False
  except ValueError: pass

  print("OK")
  """--------------------- Type Errors over LBLs ---------------------"""
  print("Type errors over LBLs  ", end="", flush=True)
  # image of an LBL by an LBL
  try:   a.image(b); assert False
  except TypeError: pass

  # union of an LBL and a Transfo
  try:   x = a + t; assert False
  except TypeError: pass

  # inclusion test, LBL in Transfo:
  try:   a.included(t); assert False
  except TypeError: pass

  # contains point test, not an iterable/string:
  try:   x = 1 in a; assert False
  except TypeError: pass
  try:   x = "1" in a; assert False; print(x)
  except TypeError: pass

  print("OK")
  """--------------------- All done ---------------------"""
  print("all tests passed")


################################## MAIN ######################################
main()

# cleanup memory test:
gc.collect()
PolylibClose()
