def work(n):
    t=0
    for i in range(n):
        if i%3==0: t+=i*2
        else: t-=1
    return t
print(work(3000000))
