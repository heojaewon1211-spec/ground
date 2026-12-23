# 반복: `for`

목록이나 맵을 하나씩 돌면서 반복합니다. `end for`로 닫습니다.

## 언제 쓰나

목록에 이름을 두 개 쓰면 순서와 값, 맵에 쓰면 키와 값을 받습니다.

## 목록과 맵

```
for x in ["가", "나"]
  show x
end for
for i, x in ["가", "나"]
  show "{i}번: {x}"
end for
for name, age in {민수: 10, 지우: 12}
  show "{name} {age}살"
end for
```

출력

```
가
나
0번: 가
1번: 나
민수 10살
지우 12살
```

`continue`는 이번 차례를 건너뛰고, `break`는 반복을 끝냅니다.

```
for n in range(10)
  if n == 1
    continue
  end if
  if n == 4
    break
  end if
  show n
end for
```

출력

```
0
2
3
```

---

[← 이전: 조건](05-if.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 제한이 있는 반복 →](07-while.md)
