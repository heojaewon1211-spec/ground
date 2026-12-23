# 맵: `{ }`

이름을 붙여 값을 담습니다.

## 언제 쓰나

설정이나 사람 정보처럼 항목이 여러 개인 값을 다룰 때 씁니다. 없는 이름을 읽으면 멈추고 비슷한 이름을 알려줍니다.

## 기본 사용

```
let p = {name: "민수", age: 10}
p.age = 11
p["사는 곳"] = "서울"
show p.name
show p["사는 곳"]
show text(keys(p))
show has(p, "phone")
```

출력

```
민수
서울
["name", "age", "사는 곳"]
false
```

## 이름을 잘못 적은 경우

```
let p = {name: "민수"}
show p.nmae
```

출력 (문제를 알림)

```
a.gnd:2: failure: the map has no key 'nmae'; it has: name
    2 | show p.nmae
    fix: did you mean `name`?
    values here: p={"name": "민수"}
```

---

[← 이전: 목록](14-list.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 실패 처리 →](16-failure.md)
