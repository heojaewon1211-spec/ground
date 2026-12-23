with open("big.log") as f:
    words = f.read().lower().split()
count = {}
for w in words:
    w = w.strip()
    if len(w) > 3:
        count[w] = count.get(w, 0) + 1
top = sorted(count.items(), key=lambda p: (-p[1], p[0]))[:3]
for w, n in top:
    print(f"{w}: {n}")
