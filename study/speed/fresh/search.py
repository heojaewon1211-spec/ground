def place(xs, x):
    low = 0
    high = len(xs) - 1
    while low <= high:
        mid = (low + high) // 2
        if xs[mid] == x:
            return mid
        elif xs[mid] < x:
            low = mid + 1
        else:
            high = mid - 1
    return -1


xs = [i * 3 for i in range(5000)]
found = 0
for i in range(40000):
    if place(xs, i) >= 0:
        found += 1
print(f"found: {found}")
