letters = "abcdefghijklmnopqrstuvwxyz"


def shifted(line, by):
    out = ""
    for ch in line:
        at = letters.find(ch)
        if at >= 0:
            out += letters[(at + by) % 26]
        else:
            out += ch
    return out


line = "the quick brown fox jumps over the lazy dog, again and again"
for i in range(6000):
    line = shifted(line, i % 25 + 1)
print(line)
