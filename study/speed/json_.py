import json
with open("big.json") as f:
    people = json.load(f)
by = {}
for p in people:
    by.setdefault(p["city"], []).append(p)
for city in sorted(by):
    print(city, sum(p["age"] for p in by[city]))
