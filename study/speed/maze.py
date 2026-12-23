def steps(n):
    seen = {(0, 0): 0}
    todo = [(0, 0)]
    for x, y in todo:
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            a, b = x + dx, y + dy
            if 0 <= a < n and 0 <= b < n and (a * 3 + b * 5) % 7 != 0 and (a, b) not in seen:
                seen[(a, b)] = seen[(x, y)] + 1
                todo.append((a, b))
    return len(seen), max(seen.values())
print(*steps(200))
