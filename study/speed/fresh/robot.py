def turn(robot, way):
    order = ["N", "E", "S", "W"]
    i = "NESW".find(robot["face"])
    robot["face"] = order[(i + (1 if way == "R" else 3)) % 4]


def go(robot, seen):
    moves = {"N": [0, 1], "E": [1, 0], "S": [0, -1], "W": [-1, 0]}
    step = moves[robot["face"]]
    robot["x"] += step[0]
    robot["y"] += step[1]
    seen[f"{robot['x']},{robot['y']}"] = True


robot = {"x": 0, "y": 0, "face": "N"}
seen = {}
for i in range(40000):
    if i % 5 == 0 or i % 7 == 0:
        turn(robot, "R" if i % 3 == 0 else "L")
    else:
        go(robot, seen)
print(f"at {robot['x']},{robot['y']} after {len(seen)} places")
