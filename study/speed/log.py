import re
total = {}
with open("big.log") as f:
    for line in f:
        m = re.search(r"user=(\w+) ms=(\d+)", line)
        if m:
            total[m[1]] = total.get(m[1], 0) + int(m[2])
for k in sorted(total):
    print(k, total[k])
