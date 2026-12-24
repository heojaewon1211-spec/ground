def safe(cols, row, col):
    for r in range(row):
        if cols[r] == col or cols[r] - r == col - row or cols[r] + r == col + row:
            return False
    return True


def queens(n, row, cols):
    if row == n:
        return 1
    found = 0
    for col in range(n):
        if safe(cols, row, col):
            found += queens(n, row + 1, cols + [col])
    return found


print(f"queens: {queens(7, 0, [])}")
