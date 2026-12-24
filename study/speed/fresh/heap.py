def put_in(heap, item):
    heap.append(item)
    i = len(heap) - 1
    while i > 0 and heap[(i - 1) // 2][0] > heap[i][0]:
        up = (i - 1) // 2
        keep = heap[up]
        heap[up] = heap[i]
        heap[i] = keep
        i = up


edges = {}
for i in range(3000):
    edges[i] = [[(i * 7 + 1) % 3000, i % 9 + 1], [(i * 3 + 2) % 3000, i % 5 + 2], [(i + 1) % 3000, 9]]
far = {0: 0}
heap = []
put_in(heap, [0, 0])
at = 0
steps = 0
while at < len(heap):
    cost = heap[at][0]
    node = heap[at][1]
    at += 1
    if far[node] == cost:
        steps += 1
        for edge in edges[node]:
            next_ = cost + edge[1]
            if edge[0] not in far or next_ < far[edge[0]]:
                far[edge[0]] = next_
                heap.append([next_, edge[0]])
print(f"steps: {steps}, farthest: {max(far.values())}")
