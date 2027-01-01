# 저절로 나눠서 하기

목록의 항목마다 오래 걸리는 함수를 부르면, Ground가 컴퓨터의 여러 코어에 저절로 나눠 맡깁니다.

## 언제 쓰나

따로 적을 것은 없습니다. `map`, `filter`, `sum`, `count`, `max_by`, `min_by`, `group_by`, `count_by`, `[... for x in xs]`, `{k: v for x in xs}`에서 부르는 함수가 순수하고(`effect` 없음, 바깥의 것을 바꾸지 않음) 안에 반복이나 재귀가 있을 때입니다. 결과, 순서, 오류는 나누지 않았을 때와 똑같습니다. 30ms 넘게 남은 일만 나누므로 작은 일은 그냥 합니다. `GROUND_CORES=1`로 끄고, `GROUND_CORES=2`처럼 개수를 정할 수 있습니다. Linux에서만 나누고, Windows와 macOS에서는 차례로 합니다.

기본 사용. 200개의 답을 여러 코어가 나눠서 구합니다.

```
fn steps(start: int)
  example steps(6) is 8
  var n = start
  var count = 0
  while n != 1 upto 1000
    n = if n % 2 == 0 then n // 2 else 3 * n + 1
    count += 1
  end while
  return count
end steps

show max([steps(n) for n in range(1, 200)])
```

출력

```
124
```

`effect`가 있는 함수는 나누지 않습니다. 순서가 중요하기 때문입니다.

```
fn hello(name) effect
  show name
  return len(name)
end hello

show sum(map(["감", "사과"], n -> hello(n)))
```

출력

```
감
사과
3
```

---

[← 이전: 스스로 알리기](36-note.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 파일과 명령을 쓰는 함수의 예제 →](38-world.md)
