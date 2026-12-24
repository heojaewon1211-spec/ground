def zeros(n):
    return [[0 for c in range(n)] for r in range(n)]


def times(a, b):
    n = len(a)
    out = zeros(n)
    for i in range(n):
        for j in range(n):
            s = 0
            for k in range(n):
                s += a[i][k] * b[k][j]
            out[i][j] = s % 1000
    return out


m = [[(i * j) % 10 for j in range(40)] for i in range(40)]
for i in range(12):
    m = times(m, m)
print(f"corner: {m[3][5]}")
