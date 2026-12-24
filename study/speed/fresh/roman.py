values = [[1000, "M"], [900, "CM"], [500, "D"], [400, "CD"], [100, "C"], [90, "XC"], [50, "L"], [40, "XL"], [10, "X"], [9, "IX"], [5, "V"], [4, "IV"], [1, "I"]]


def roman(n):
    left = n
    out = ""
    for pair in values:
        while left >= pair[0]:
            out += pair[1]
            left -= pair[0]
    return out


size = 0
for i in range(1, 15000):
    size += len(roman(i % 3999 + 1))
print(f"letters: {size}")
