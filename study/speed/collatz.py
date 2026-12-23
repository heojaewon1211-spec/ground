def length(n):
    k = 1
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        k += 1
    return k
print(max(length(i) for i in range(1, 12000)))
