# 글자 찾기: `find`, `match`

`find`는 글자의 위치를, `match`는 정규식에 맞는 부분을 찾습니다. 둘 다 찾을 대상이 먼저 옵니다.

## 언제 쓰나

정해진 글자를 찾을 때는 `find`, 숫자나 날짜처럼 모양으로 찾을 때는 `match`를 씁니다.

`find`는 Python처럼 위치를 주고, 없으면 -1입니다.

```
show find("hello", "l")
show find("hello", "z")
```

출력

```
2
-1
```

`match`는 찾은 부분을 주고, 없으면 실패합니다.

```
let m = match("file12.txt", '([a-z]+)(\d+)')
show m.text
show m.groups[1]
show match("file", '\d+') ?? "숫자 없음"
```

출력

```
file12
12
숫자 없음
```

## 모두 찾기와 바꾸기

```
show match_all("a1 b22", '\d+') |> map(m -> m.text)
show match_replace("a1 b22", '\d+', "#")
```

출력

```
1
22
a# b#
```

`find`에 정규식을 넣으면 알려줍니다.

```
show find("a1", '\d')
```

출력 (문제를 알림)

```
a.gnd:1: pattern: `find` looks for plain text, but this is a regular expression
    1 | show find("a1", '\d')
    fix: write `match(text, '...')`, which gives {text, groups, at}; for the position alone add `.at`
1 problem(s); nothing was run
```

---

[← 이전: 이어 넘기기](11-pipe.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 점으로 부르기 →](13-dot.md)
