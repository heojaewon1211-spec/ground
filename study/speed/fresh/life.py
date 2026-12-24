def step(cells):
    rows = len(cells)
    cols = len(cells[0])
    following = [[0 for c in range(cols)] for r in range(rows)]
    for r in range(rows):
        for c in range(cols):
            near = 0
            for a in range(max(0, r - 1), min(rows, r + 2)):
                for b in range(max(0, c - 1), min(cols, c + 2)):
                    if a != r or b != c:
                        near += cells[a][b]
            if near == 3 or near == 2 and cells[r][c] == 1:
                following[r][c] = 1
    return following


cells = [[1 if (r * 7 + c * 3) % 5 == 0 else 0 for c in range(60)] for r in range(60)]
for i in range(40):
    cells = step(cells)
print(f"alive: {sum(sum(row) for row in cells)}")
