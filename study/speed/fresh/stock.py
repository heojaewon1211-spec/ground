stock = {}
for i in range(200000):
    shop = f"s{i % 7}"
    item = f"i{i % 50}"
    if shop not in stock:
        stock[shop] = {}
    if item not in stock[shop]:
        stock[shop][item] = 0
    stock[shop][item] += i % 9
for shop in sorted(stock):
    print(f"{shop}: {len(stock[shop])} items, {sum(stock[shop].values())} pieces")
