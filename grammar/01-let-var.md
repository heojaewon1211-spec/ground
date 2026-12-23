# 값 만들기: `let`, `var`

`let`은 바꿀 수 없는 값, `var`는 바꿀 수 있는 값을 만듭니다.

## 언제 쓰나

대부분은 `let`을 씁니다. 개수를 세거나 합계를 쌓을 때만 `var`를 씁니다.

## 기본 사용

```
let name = "민수"
var count = 0
count = count + 1
count += 10
show "{name}: {count}"
```

출력

```
민수: 11
```

내장 함수와 같은 이름도 쓸 수 있습니다. 괄호를 붙이면 함수, 안 붙이면 내 값입니다.

```
let lines = lines("가\n나")
show len(lines)
```

출력

```
2
```

`let`을 바꾸려고 하면 실행 전에 막고 고치는 법을 알려줍니다.

```
let a = 1
a = 2
```

출력 (문제를 알림)

```
a.gnd:2: constant: `a` cannot change: it was made with `let`, `for` or as a parameter
    2 | a = 2
    fix: declare it with `var a = ...`
1 problem(s); nothing was run
```

---

[목차](../README.md#문법-하나씩-보기) | [다음: 값의 종류 →](02-types.md)
