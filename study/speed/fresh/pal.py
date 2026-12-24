def longest(s):
    best = ""
    for i in range(len(s)):
        for wide in [0, 1]:
            a = i
            b = i + wide
            while a >= 0 and b < len(s) and s[a] == s[b]:
                a -= 1
                b += 1
            if b - a - 1 > len(best):
                best = s[a + 1:b]
    return best


line = "".join(str(i * i % 7) for i in range(300))
print(f"longest: {len(longest(line))}")
