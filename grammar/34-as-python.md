# Python처럼 써도 되는 것

`[식 for x in 리스트 if 조건]`, `a if c else b`, `True`, `False`, `None`, `f"..."`, `s.startswith(p)`, `s.endswith(p)`, `s.strip()`은 Python에서처럼 써도 됩니다.

## 언제 쓰나

AI가 Python 버릇대로 써도 한 번에 돌아가게 하려는 것입니다. `[...]` 안의 `for`에는 이름을 하나만 쓸 수 있습니다.

## 기본 사용

```
let xs = [3, 1, 2]
show [x * 2 for x in xs if x > 1]
show "많음" if len(xs) > 2 else "적음"
```

출력

```
6
4
많음
```

맵도 만들 수 있습니다.

```
show {w: len(w) for w in ["감", "바나나"]}
```

출력

```
{"감": 1, "바나나": 3}
```

---

[← 이전: 다른 언어의 말을 썼을 때](33-other-words.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 스스로 알리기 →](35-note.md)
