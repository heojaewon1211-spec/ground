# 값의 종류

숫자, 글자, 참/거짓, 없음, 목록, 맵이 있습니다. `kind(x)`로 종류를 확인합니다.

## 언제 쓰나

다른 종류끼리는 비교하거나 더할 수 없습니다. 조용히 틀린 결과가 나오는 일을 막기 위해서입니다.

## 종류 확인

```
show kind(3)
show kind("글자")
show kind(true)
show kind(none)
show kind([1, 2])
show kind({a: 1})
```

출력

```
number
text
bool
none
list
map
```

다른 종류를 비교하면 실행 전에 알려줍니다.

```
show "1" == 1
```

출력 (문제를 알림)

```
a.gnd:1: kind: comparing text with number is always false
    1 | show "1" == 1
    fix: convert one side: `number(x)` or `text(x)`
1 problem(s); nothing was run
```

글자를 숫자로 바꾸려면 `number`를 씁니다.

```
show number("1") == 1
```

출력

```
true
```

---

[← 이전: 값 만들기](01-let-var.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 글자 →](03-text.md)
