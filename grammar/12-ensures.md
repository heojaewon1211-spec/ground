# 함수의 약속: `ensures`

함수가 돌려주는 값이 항상 지켜야 할 조건을 적습니다. `result`가 돌려주는 값입니다.

## 언제 쓰나

예제가 미처 생각하지 못한 입력에서 틀리는 함수를 찾습니다. `ground test`가 입력을 많이 만들어 약속을 깨뜨려 봅니다. 증명이 아니라 시험이므로, 못 찾았다고 완전히 맞다는 뜻은 아닙니다.

## 약속을 지키는 함수.

```
fn pay(price: number 0..50, percent: number 0..90) -> number
  ensures result >= 0 and result <= price
  example pay(50, 10) is 45
  return price - price * percent / 100
end pay
```

출력

```
a.gnd: `pay` kept its promises for every one of 4641 whole-number inputs
a.gnd: 1 example(s) passed, 0 failed
```

예제는 통과하지만 약속을 어기는 함수를 찾아냅니다.

```
fn without_blank(xs: [text]) -> [text]
  ensures "" not in result
  example without_blank(["a", ""]) is ["a"]
  return if len(xs) > 1 then filter(xs, x -> x != "") else xs
end without_blank
```

출력 (문제를 알림)

```
a.gnd:2: ensures: `without_blank([""])`: this promise does not hold for the result [""]
    2 | ensures "" not in result
    fix: correct the function, or the promise if that is what is wrong
a.gnd: 1 example(s) passed, 0 failed, 1 promise(s) broken
```

실행 중에도 확인합니다.

```
fn half(n: number) -> number
  ensures result < n
  example half(10) is 5
  return n / 2
end half

show half(-4)
```

출력 (문제를 알림)

```
a.gnd:2: ensures: this promise does not hold for the result -2.0
    2 | ensures result < n
    fix: correct the function, or the promise if that is what is wrong
    values here: n=-4, result=-2.0
```

---

[← 이전: 자료의 모양](11-shape.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 부작용 표시 →](13-effect.md)
