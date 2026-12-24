def tokens(s):
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if "0" <= c <= "9":
            n = c
            while i + 1 < len(s) and "0" <= s[i + 1] <= "9":
                i += 1
                n += s[i]
            out.append(n)
        elif c != " ":
            out.append(c)
        i += 1
    return out


def worth(s):
    ts = tokens(s)
    total = 0
    term = int(ts[0])
    i = 1
    while i < len(ts):
        n = int(ts[i + 1])
        if ts[i] == "*":
            term = term * n
        else:
            total += term
            term = -n if ts[i] == "-" else n
        i += 2
    return total + term


sum_all = 0
for i in range(12000):
    sum_all += worth(f"{i} + 3 * {i % 17} - 12 * 2")
print(sum_all)
