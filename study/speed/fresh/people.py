people = [{"name": f"p{i}", "age": i * 7 % 90, "team": f"t{i % 12}"} for i in range(60000)]
teams = {}
for p in people:
    if p["team"] not in teams:
        teams[p["team"]] = []
    teams[p["team"]].append(p)
for team in sorted(teams):
    grown = [p for p in teams[team] if p["age"] >= 18]
    oldest = sorted(grown, key=lambda p: -p["age"])[:3]
    print(f"{team} {len(grown)} {', '.join(p['name'] for p in oldest)} {round(sum(p['age'] for p in grown) / len(grown), 2)}")
