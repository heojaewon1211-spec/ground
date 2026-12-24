# Python처럼 써도 되는 것

`[식 for x in 리스트 if 조건]`, `a if c else b`, `True`, `False`, `None`, `f"..."`, `s.startswith(p)`, `s.endswith(p)`, `s.strip()`, `int(x)`, `float(x)`, `str(x)`는 Python에서처럼 써도 됩니다. JavaScript의 `조건 ? a : b`, `!x`, `&&`, `||`도 알아듣습니다.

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

`int(x)`는 숫자를 잘라내지 않습니다. 정수가 아니면 멈춥니다.

```
show int("7") + 1
show int(3.7)
```

출력 (문제를 알림)

```
8
a.gnd:2: failure: the value must be int, got 3.7
    2 | show int(3.7)
```

정규식의 묶음은 `.groups[0]`부터 셉니다. Python의 `.group(1)`도 되고, 묶음이 하나뿐일 때 `.groups[1]`이라고 써도 알아듣습니다.

```
let line = "고양이 4.5 kg"
show match(line, '(\S+) kg').groups[0]
show match(line, '(\S+) kg').group(1)
```

출력

```
4.5
4.5
```

---

[← 이전: 다른 언어의 말을 썼을 때](34-other-words.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 스스로 알리기 →](36-note.md)
