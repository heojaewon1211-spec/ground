# 자료의 모양: `shape`

표나 JSON에 어떤 칸이 있고 각 칸에 무엇이 들어가는지 한 줄로 적습니다.

## 언제 쓰나

자료가 바뀌거나 망가졌을 때 조용히 틀린 답을 내는 일을 막습니다. 이름은 대문자로 시작하고, 없어도 되는 칸은 `?`를 붙입니다.

## CSV 읽기

```
shape Row = {name: text, hours: number 0..80, memo: text?}

let rows = read_csv("hours.csv") as [Row]
show sum(map(rows, r -> r.hours))
```

출력

```
14
```

값이 이상하면 몇 번째 자료의 어느 칸인지 알려줍니다.

```
shape Row = {name: text, hours: number 0..80}

let rows = csv_parse("name,hours\n민수,8\n지우,-20\n") as [Row]
show sum(map(rows, r -> r.hours))
```

출력 (문제를 알림)

```
a.gnd:3: failure: item 2, `hours` must be number 0..80, got -20
    3 | let rows = csv_parse("name,hours\n민수,8\n지우,-20\n") as [Row]
```

칸 이름을 잘못 쓰면 실행하기 전에 찾습니다.

```
shape Row = {name: text, hours: number 0..80}

let rows = read_csv("hours.csv") as [Row]
show map(rows, r -> r.huors)
```

출력 (문제를 알림)

```
a.gnd:4: undefined: there is no `huors` in Row
    4 | show map(rows, r -> r.huors)
    fix: did you mean `hours`?
1 problem(s); nothing was run
```

칸 사이의 관계는 `where`로 적습니다.

```
shape Trip = {start: date, end: date} where start <= end

show {start: "2026-05-01", end: "2026-05-11"} as Trip
show {start: "2026-05-11", end: "2026-05-01"} as Trip
```

출력 (문제를 알림)

```
{"start": "2026-05-01", "end": "2026-05-11"}
a.gnd:4: failure: the value breaks the rule `start <= end` of Trip: start="2026-05-11", end="2026-05-01"
    4 | show {start: "2026-05-11", end: "2026-05-01"} as Trip
```

한 줄에 하나씩만 있어야 하는 자료는 `by`로 적습니다. 같은 것이 두 번 나오면 멈춥니다.

```
shape Stock = {item: text, count: int 0..}

let rows = csv_parse("item,count\n펜,30\n컵,5\n펜,30\n") as [Stock by item]
show sum(map(rows, r -> r.count))
```

출력 (문제를 알림)

```
a.gnd:3: failure: item 1 and item 3 have the same `item`: "펜"
    3 | let rows = csv_parse("item,count\n펜,30\n컵,5\n펜,30\n") as [Stock by item]
```

함수에도 씁니다.

```
shape Item = {name: text, price: number 0..}

fn total(items: [Item]) -> number
  example total([{name: "펜", price: 3}]) is 3
  return sum(map(items, x -> x.price))
end total

show total([{name: "가방", price: 40}, {name: "컵", price: 8}])
```

출력

```
48
```

---

[← 이전: 글자에서 값 꺼내기](11-cut.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 함수의 약속 →](13-ensures.md)
