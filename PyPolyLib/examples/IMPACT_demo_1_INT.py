from pypolylib import LBL

a = LBL("{(i, j) | -4 <= i <= 6, -2 <= j <= 8}")
b = LBL("{(i, j) | 2 <= i <= 10, i <= 2j, j <= i-1}")

print(f"a = {a}")
print(f"b = {b}")

u  = a.union(b)
da = a.difference(b)
db = b.difference(a)
i  = a.intersection(b)

print(f"a + b = {u}")
print(f"a - b = {da}")
print(f"b - a = {db}")
print(f"a * b = {i}")

##############################################################################

print("scan of i:", end=" ")
for z in i:
  print(z, end= " ")
print()

print(f"set(i) = {set(i)}")


# DO NOT SHOW THE PLOTS ON THE FIRST DEMO.
##############################################################################
# 1. plot a and b and i
# 2. all of them in the same window

# plots: da, db and i in the same window
da.plot(subplot=True, color="yellow")
db.plot(subplot=True, color="green")
i.plot(color="black")

