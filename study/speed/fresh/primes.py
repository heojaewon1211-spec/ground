def prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


n = 0
for i in range(40000):
    if prime(i):
        n += 1
print(f"primes: {n}")
