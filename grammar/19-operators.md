# 연산자

계산, 비교, 논리 연산자입니다.

## 언제 쓰나

`and`, `or`, `not`은 글자로 씁니다. `n += 1`처럼 줄여 쓸 수 있습니다. 비교는 이어 쓸 수 없어서 `1 < x and x < 5`처럼 적습니다.

## 계산과 비교

```
show 7 + 2 * 3
show 7 / 2
show 7 // 2
show 7 % 2
show 3 != 4
show 1 < 2 and not false
show "a" not in ["b"]
```

출력

```
13
3.5
3
1
true
true
true
```

`matches`는 정규식과 맞는지 봅니다.

```
show "file12.txt" matches '\d+'
show find('\d+', "file12.txt").text
```

출력

```
true
12
```

---

[← 이전: 추측 확정](18-settle.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 파일 나누기 →](20-use.md)
