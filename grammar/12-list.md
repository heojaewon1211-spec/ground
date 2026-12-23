# 목록: `[ ]`

값을 순서대로 담습니다. 번호는 0부터이고 `-1`은 마지막입니다.

## 언제 쓰나

여러 값을 모으고 고르고 정렬할 때 씁니다. `push`는 목록 자체를 바꾸고, 나머지 함수는 새 목록을 돌려줍니다.

## 기본 사용

```
let xs = [5, 3, 8]
push(xs, 1)
show xs[0]
show xs[-1]
show len(xs)
show text(sort(xs))
show text(slice(xs, 1, 3))
show 8 in xs
```

출력

```
5
1
4
[1, 3, 5, 8]
[3, 8]
true
```

---

[← 이전: 이어 넘기기](11-pipe.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 맵 →](13-map.md)
