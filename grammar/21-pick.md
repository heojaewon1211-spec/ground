# 하나만 고르기: `only`, `max_by`, `key_by`

답이 하나로 정해지지 않으면 아무거나 고르지 않고 실패합니다.

## 언제 쓰나

같은 이름이 두 줄 있거나 1등이 둘일 때 조용히 하나를 고르는 실수를 막습니다.

## 기본 사용

```
let votes = {민수: 3, 지우: 5}
show max_by(keys(votes), n -> votes[n])
show only(filter([3, 8, 40], p -> p > 10))
```

출력

```
지우
40
```

같은 것이 둘이면 멈춥니다.

```
let rows = [{item: "컵", price: 8}, {item: "컵", price: 11}]
show key_by(rows, r -> r.item).컵.price
```

출력 (문제를 알림)

```
a.gnd:2: failure: key_by: two items have the key "컵": {"item": "컵", "price": 8} and {"item": "컵", "price": 11}
    2 | show key_by(rows, r -> r.item).컵.price
    fix: when that is fine, use `group_by`
    values here: rows=[{"item": "컵", "price": 8}, {"item": "컵", "price": 11}]
```

## 묶기와 세기

```
let words = ["가지", "감", "나비"]
show sum(words, w -> len(w))
show count(words, w -> len(w) == 2)
show group_by(words, w -> w[0])
show count_by(words, w -> len(w))
```

출력

```
5
2
{"가": ["가지"], "감": ["감"], "나": ["나비"]}
{"2": 2, "1": 1}
```

---

[← 이전: 맵](20-map.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 날짜 →](22-date.md)
