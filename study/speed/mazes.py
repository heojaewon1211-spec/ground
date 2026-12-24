def maze(n, seed):
    x = seed
    grid = [[True for c in range(n)] for r in range(n)]
    for r in range(n):
        for c in range(n):
            x = (x * 1103515245 + 12345) % 2147483648
            grid[r][c] = x // 65536 % 10 > 2 or r + c < 2 or r + c > 2 * n - 4
    return grid


def shortest(n, seed):
    open_ = maze(n, seed)
    seen = [[False for c in range(n)] for r in range(n)]
    seen[0][0] = True
    edge = [(0, 0)]
    steps = 0
    while edge:
        following = []
        for r, c in edge:
            if r == n - 1 and c == n - 1:
                return steps
            for a, b in ((r + 1, c), (r, c + 1), (r - 1, c), (r, c - 1)):
                if 0 <= a < n and 0 <= b < n and open_[a][b] and not seen[a][b]:
                    seen[a][b] = True
                    following.append((a, b))
        edge = following
        steps += 1
    return 0


paths = [shortest(60, i) for i in range(200)]
print(f"solved: {sum(p > 0 for p in paths)}, longest: {max(paths)}")
