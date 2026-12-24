prices = {"apple": 1.2, "pear": 0.8, "milk": 2.5, "bread": 3.1}
lines_in = [f"{['ann', 'bob', 'cid'][i % 3]},{['apple', 'pear', 'milk', 'bread'][i % 4]},{i % 6 + 1}" for i in range(50000)]
carts = {}
for line in lines_in:
    parts = line.split(",")
    who = parts[0]
    item = parts[1]
    n = int(parts[2])
    if who not in carts:
        carts[who] = {"total": 0, "items": {}}
    cart = carts[who]
    cart["total"] += prices[item] * n
    if item not in cart["items"]:
        cart["items"][item] = 0
    cart["items"][item] += n
for who, cart in carts.items():
    best = sorted(cart["items"], key=lambda k: -cart["items"][k])[0]
    print(f"{who} {round(cart['total'], 2)} {best} {cart['items'][best]}")
