def pack(s):
    out = ""
    i = 0
    while i < len(s):
        n = 1
        while i + n < len(s) and s[i + n] == s[i]:
            n += 1
        out += f"{s[i]}{n}"
        i += n
    return out


row = "".join(["a", "bb", "ccc", "aaaa"])
size = 0
for i in range(6000):
    size += len(pack(row + str(i)))
print(f"size: {size}")
