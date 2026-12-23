# 다른 언어의 말을 썼을 때

`print`, `None`, `append`처럼 다른 언어에서 쓰는 말을 쓰면, Ground에서는 어떻게 적는지 알려줍니다.

## 언제 쓰나

AI가 틀려도 한 번에 고칠 수 있게 하려는 기능입니다. 문제는 처음 하나만이 아니라 모두 보여줍니다.

한꺼번에 알려줍니다.

```
let xs = [1]
xs.append(2)
print(xs)
show None
```

출력 (문제를 알림)

```
a.gnd:2: undefined: `append` is not defined
    2 | xs.append(2)
    fix: Ground has no `append`; write `push(list, x)`
a.gnd:3: undefined: `print` is not defined
    3 | print(xs)
    fix: Ground has no `print`; write `show x`
a.gnd:4: undefined: `None` is not defined
    4 | show None
    fix: Ground has no `None`; write `none`
3 problem(s); nothing was run
```

---

[← 이전: Python 부르기](27-python.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 주석 →](29-comment.md)
