out = []
for i in range(200000):
    s = f"item {i}"
    if s.endswith("7"):
        out.append(s.upper().replace(" ", "-"))
print(len(out), len(",".join(out)))
