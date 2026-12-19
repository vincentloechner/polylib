from pypolylib import LBL, Transfo

a = LBL("i, j | -4 <= i <= 6, j >= -2, j <= 8")
c = LBL("i, j | 1 <= i <= 5, 1 <= j <= i")
t = Transfo("i, j -> 2i, 2i-j")
new_b = t(c)
# or directly: new_b = LBL("2i, 2i-j | 1 <= i <= 5, 1 <= j <= i")

# also valid: take b from example 1, and intersect with even i's
b = LBL("{(i, j) | 2 <= i <= 10, i <= 2j, j <= i-1}")
even = LBL("2i, j | ")
# or: even = LBL("i,j | i = 2x") - x is an existential variable
print(f"b*even == new_b: {b*even == new_b}")

##############################################################################

print(f"new_b = {new_b}")

u  = a + new_b  # union
da = a - new_b  # difference
db = new_b - a
i  = a * new_b  # intersection

print(f"a - new_b = {da}")
print(f"new_b - a = {db}")
print(f"a * new_b = {i}")

##############################################################################

# plots: da, db and i in the same window
da.plot(subplot=True, color="yellow")
db.plot(subplot=True, color="green")
i.plot(color="black")

# # this time da is the union of 3 LBLs.
# # the library keeps the largest possible LBLs in the union.
# # you can split it using da.disjoint() but it can be complex!
# da.disjoint().plot()


##############################################################################
### plotting (a-i) and i in window1 and (b-i).disjoint() in window2

# plot (the border of a) and (a as Z-domain) in window1:
a.plot(subplot=True, show_points=False, title="a - i", color="black")
da.disjoint().plot(bg=True) #random colors --, color="yellow")
      # leave this window open in background

# plot (the border of b), db, and i in window2:
b.plot(subplot=True, show_points=False, color="black", title="b + i")
db.plot(subplot=True, color="darkgreen")
i.plot(bg=False, color="cyan", opacity=.5)
