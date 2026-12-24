def wrap(s, width):
    out = []
    line = ""
    for word in s.split():
        if line == "":
            line = word
        elif len(line) + 1 + len(word) <= width:
            line = line + " " + word
        else:
            out.append(line)
            line = word
    if line != "":
        out.append(line)
    return out


words = " ".join(f"word{i % 100}" for i in range(60000))
rows = wrap(words, 60)
print(f"{len(rows)} lines, longest {max(len(r) for r in rows)}")
