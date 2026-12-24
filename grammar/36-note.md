# 스스로 알리기: `note:`

프로그램이 예상한다고 적지 않은 일이 자료에서 일어나면, Ground가 묻지 않아도 알려줍니다.

## 언제 쓰나

따로 적을 것은 없습니다. 0보다 작을 수 없는 두 값을 뺐는데 음수가 나왔을 때와, `lines(read(...))`나 `lines(run([...]).out)`로 읽은 것이 비어 있을 때 알립니다. 프로그램은 멈추지 않고, 알림은 오류 출력(stderr)으로 나갑니다. 읽기가 비었다는 알림은 함수 밖에서만 나옵니다.

## 물통보다 많은 물

```
let tank = {capacity: 900, level: 6400} as {capacity: number 0.., level: number 0..}
show "남은 자리: {tank.capacity - tank.level}"
```

출력

```
남은 자리: -5500
a.gnd:2: note: two amounts leave -5500, which is below zero
    2 | show "남은 자리: {tank.capacity - tank.level}"
    fix: say what must hold, `as {...} where b <= a`, or that it is fine, `let change: number = a - b`
```

음수여도 되면 종류를 적습니다. 그러면 알리지 않습니다.

```
let shop = {income: 500, cost: 700} as {income: number 0.., cost: number 0..}
let profit: number = shop.income - shop.cost
show "이익: {profit}"
```

출력

```
이익: -200
```

안 되면 `where`로 적습니다. 그러면 멈춥니다.

```
let tank = {capacity: 900, level: 6400} as {capacity: number 0.., level: number 0..} where level <= capacity
show "남은 자리: {tank.capacity - tank.level}"
```

출력 (문제를 알림)

```
a.gnd:1: failure: the value breaks the rule `level <= capacity` of its shape: capacity=900, level=6400
    1 | let tank = {capacity: 900, level: 6400} as {capacity: number 0.., level: number 0..} where level <= capacity
```

---

[← 이전: Python처럼 써도 되는 것](35-as-python.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 저절로 나눠서 하기 →](37-share.md)
