# LCG with user input
m = int(input("m = "))
a = int(input("a = "))
c = int(input("c = "))
Z = int(input("Z0 = "))
n = int(input("Find Zn for n = "))

for i in range(n):
    Z = (a * Z + c) % m

print(f"Z{n} =", Z)
