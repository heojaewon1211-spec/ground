import csv
with open("big.csv", newline="") as f:
    rows = list(csv.DictReader(f))
print(len(rows), sum(float(r["hours"]) for r in rows))
