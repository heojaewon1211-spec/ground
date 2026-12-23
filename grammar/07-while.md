# 제한이 있는 반복: `while`, `upto`

조건이 참인 동안 반복합니다. 최대 횟수를 `upto`로 꼭 적어야 합니다.

## 언제 쓰나

끝나지 않는 반복을 막습니다. 한도를 넘으면 조용히 끝나지 않고 오류로 알립니다.

## 기본 사용

```
var n = 1
while n < 50 upto 100
  n = n * 2
end while
show n
```

출력

```
64
```

## 한도를 넘은 경우

```
var n = 1
while n > 0 upto 5
  n = n + 1
end while
```

출력 (문제를 알림)

```
a.gnd:2: limit: the loop is still going after its limit of 5 rounds
    2 | while n > 0 upto 5
    fix: the condition may never become false; if it is right, raise `upto`
    values here: n=6
```

---

[← 이전: 반복](06-for.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 함수 →](08-fn.md)
