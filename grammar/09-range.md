# 값의 범위: `number 0..100`

숫자가 있어야 할 범위를 적습니다. 벗어나면 멈춥니다.

## 언제 쓰나

파일에서 읽은 값이 말이 안 될 때(할인율 250%, 나이 -3) 그대로 계산하는 일을 막습니다. `0..`은 0 이상, `..100`은 100 이하입니다.

## 기본 사용

```
let percent: number 0..100 = number("25")
show 200 - 200 * percent / 100
```

출력

```
150.0
```

범위를 벗어나면 멈춥니다.

```
let percent: number 0..100 = number("250")
show 200 - 200 * percent / 100
```

출력 (문제를 알림)

```
a.gnd:1: failure: `percent` must be number 0..100, got 250
    1 | let percent: number 0..100 = number("250")
```

바뀌는 값에도 계속 적용됩니다.

```
var stock: number 0.. = 2
stock -= 1
show stock
stock -= 5
```

출력 (문제를 알림)

```
1
a.gnd:4: failure: `stock` must be number 0.., got -4
    4 | stock -= 5
    values here: stock=1
```

---

[← 이전: 함수](08-fn.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 함수의 약속 →](10-ensures.md)
