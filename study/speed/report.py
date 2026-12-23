import csv
with open("big.csv", newline="") as f:
    rows = [r for r in csv.DictReader(f) if int(r["hours"]) > 40]
months = {}
for r in rows:
    m = r["when"][:7]
    months.setdefault(m, []).append(int(r["hours"]))
for m in sorted(months):
    print(f"{m} {len(months[m])} {sum(months[m]) / len(months[m]):.1f}")
