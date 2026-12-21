from pypolylib import LBL, Transfo

# a is a rectangular parallelepiped touching the origin on its j face
# (only even j's)
# extended to an l dimension controlling its size
a = LBL("{(i, 2j, k, l) | -2-l <= i <= 3+l, 0 <= j <= l+2, 0 <= k <= l, l >= 0}")
print(a)

t = Transfo("i,j,k,l -> i,j+l,k+10l")
t(a).plot(zoom_multiplier=100)

