from pypolylib import LBL, Transfo


a = LBL("{(i, j) | 1 <= i <= 20, 10i <= 50j <= 15i}")
t = Transfo("(i, j -> i+2j)")

# plot:
t(a).plot(subplot=True); a.plot()


#########################################################################
# Z-domain: 4 parts

# # get a view of the Z-domain just on the j=-1 axis:
# view = Transfo("i -> i, -1")
# view(t(a).zdomain()).plot(subplot=True)
# t(a).plot(subplot=True); a.plot()


#########################################################################
# show t(a) in the space with its existential variable:
ta_full = eval(str(t(a)).replace("(i)", "(i,j)"))
view = Transfo("i -> i, -1")
view(t(a).zdomain()).plot(subplot=True)
ta_full.plot(subplot=True)
t(a).plot(subplot=True)
a.plot()
