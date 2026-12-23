def primes(n):
    ok = [True] * n
    out = []
    for i in range(2, n):
        if ok[i]:
            out.append(i)
            for j in range(i, (n - 1) // i + 1):
                ok[i * j] = False
    return out
print(len(primes(600000)))
