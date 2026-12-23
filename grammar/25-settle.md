# 추측 확정: `settle`, `by`

증거를 대고 추측 표시를 없앱니다.

## 언제 쓰나

값을 실제로 확인한 뒤에 씁니다. 증거가 비어 있으면 거부합니다. 증거가 맞는 내용인지까지 판단하지는 못합니다.

## 기본 사용

```
let rate = guess 1400 because "확인 전"
let checked = settle rate by "은행 고시 환율 1400원"
show 20 * checked
```

출력

```
28000
```

## 증거가 없으면

```
let rate = guess 1400 because "확인 전"
show settle rate by ""
```

출력 (문제를 알림)

```
a.gnd:2: failure: the evidence for `settle` is empty
    2 | show settle rate by ""
    values here: rate=1400
```

---

[← 이전: 추측이 따라가는 범위](24-guess-flow.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 연산자 →](26-operators.md)
