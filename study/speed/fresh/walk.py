near = {}
for i in range(20000):
    near[i] = [(i * 2 + 1) % 20000, (i * 3 + 2) % 20000, (i + 7) % 20000]


def reach(near, start):
    seen = {start}
    todo = [start]
    at = 0
    while at < len(todo):
        for n in near[todo[at]]:
            if n not in seen:
                seen.add(n)
                todo.append(n)
        at += 1
    return len(seen)


print(f"reached: {reach(near, 0) + reach(near, 5) + reach(near, 9)}")
