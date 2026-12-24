def best(weights, values, room):
    table = [[0 for w in range(room + 1)] for i in range(len(weights) + 1)]
    for i in range(1, len(weights) + 1):
        for w in range(room + 1):
            table[i][w] = table[i - 1][w]
            if weights[i - 1] <= w and table[i - 1][w - weights[i - 1]] + values[i - 1] > table[i][w]:
                table[i][w] = table[i - 1][w - weights[i - 1]] + values[i - 1]
    return table[len(weights)][room]


weights = [i * 7 % 23 + 1 for i in range(200)]
worth = [i * 13 % 37 + 3 for i in range(200)]
print(f"best: {best(weights, worth, 2000)}")
