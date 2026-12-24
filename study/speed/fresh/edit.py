def distance(a, b):
    before = [j for j in range(len(b) + 1)]
    for i in range(1, len(a) + 1):
        row = [i]
        for j in range(1, len(b) + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            row.append(min(before[j] + 1, row[j - 1] + 1, before[j - 1] + cost))
        before = row
    return before[len(b)]


total = 0
for i in range(120):
    total += distance(f"the quick brown fox {i}", f"a lazy dog jumped {i * 3} times")
print(f"distance: {total}")
