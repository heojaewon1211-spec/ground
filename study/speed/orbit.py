def run(steps):
    p = {"x": 1.0, "y": 0.0, "vx": 0.0, "vy": 1.0}
    for _ in range(steps):
        r = (p["x"] * p["x"] + p["y"] * p["y"]) * 1.0
        p["vx"] -= p["x"] / r * 0.001
        p["vy"] -= p["y"] / r * 0.001
        p["x"] += p["vx"] * 0.001
        p["y"] += p["vy"] * 0.001
    return p["x"]
print(round(run(150000), 6))
