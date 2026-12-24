def gcd(a, b):
    x = a
    y = b
    while y != 0:
        rest = x % y
        x = y
        y = rest
    return x


pairs = 0
for a in range(1, 260):
    for b in range(1, 260):
        if gcd(a, b) == 1:
            pairs += 1
print(f"pairs: {pairs}")
