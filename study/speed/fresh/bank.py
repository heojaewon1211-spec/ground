accounts = [{"name": f"a{i}", "money": 100, "log": []} for i in range(50)]


def move_money(accounts, a, b, amount):
    src = accounts[a]
    to = accounts[b]
    if src["money"] < amount:
        return False
    src["money"] -= amount
    to["money"] += amount
    src["log"].append(-amount)
    to["log"].append(amount)
    return True


failed = 0
for i in range(60000):
    if not move_money(accounts, i % 50, (i * 7 + 3) % 50, i % 40):
        failed += 1
print(f"failed: {failed}, money: {sum(a['money'] for a in accounts)}, longest: {max([len(a['log']) for a in accounts])}")
