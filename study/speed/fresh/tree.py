def add(node, x):
    if x < node["value"]:
        if node["left"] is None:
            node["left"] = {"value": x, "left": None, "right": None}
        else:
            add(node["left"], x)
    else:
        if node["right"] is None:
            node["right"] = {"value": x, "left": None, "right": None}
        else:
            add(node["right"], x)


def depth(node):
    if node is None:
        return 0
    return 1 + max(depth(node["left"]), depth(node["right"]))


root = {"value": 5000, "left": None, "right": None}
x = 1
for i in range(5000):
    x = (x * 211 + 7) % 10007
    add(root, x)
print(f"depth: {depth(root)}")
