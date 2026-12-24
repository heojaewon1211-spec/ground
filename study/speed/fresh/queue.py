def serve(n):
    waiting = [{"id": i, "left": i % 5 + 1, "served": 0} for i in range(n)]
    clock = 0
    at = 0
    while at < len(waiting):
        who = waiting[at]
        clock += 1
        if who["left"] > 1:
            waiting.append({"id": who["id"], "left": who["left"] - 1, "served": clock})
        at += 1
    return max(w["served"] for w in waiting)


print(f"last: {serve(60000)}")
