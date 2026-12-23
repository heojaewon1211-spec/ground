xs = [{"id": i, "v": i * 7919 % 100003} for i in range(150000)]
xs = [x for x in xs if x["v"] % 3 == 0]
xs.sort(key=lambda x: x["v"])
print(xs[0]["id"], xs[-1]["id"], max(x["id"] for x in xs))
