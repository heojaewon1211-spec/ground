words=[f"w{i%500}" for i in range(300000)]
c={}
for w in words: c[w]=c.get(w,0)+1
print(len(c), sorted(c, key=lambda k:-c[k])[0])
