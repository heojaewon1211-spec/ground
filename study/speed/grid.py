def mul(a, b):
    n = len(a)
    out = []
    for i in range(n):
        row = []
        for j in range(n):
            t = 0
            for k in range(n):
                t += a[i][k] * b[k][j]
            row.append(t)
        out.append(row)
    return out
m = [[i * j % 7 for j in range(90)] for i in range(90)]
print(mul(m, m)[3][4])
