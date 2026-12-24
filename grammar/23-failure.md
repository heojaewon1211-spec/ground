# 실패 처리: `??`, `try`, `require`

없는 파일이나 없는 키는 "실패"이고, 처리하지 않으면 프로그램이 멈춥니다.

## 언제 쓰나

`??`는 대신 쓸 값이 있을 때, `try`는 실패 이유를 보고 싶을 때, `require`는 조건이 맞는지 스스로 확인할 때 씁니다. 종류를 잘못 쓴 버그는 `??`로도 숨길 수 없습니다.

## 대신 쓸 값

```
show read("없는파일.txt") ?? "기본 내용"
```

출력

```
기본 내용
```

## 실패 이유 보기

```
let r = try number("abc")
show r.ok
show r.reason
```

출력

```
false
number: 'abc' is not a number
```

## 조건 확인

```
let age = -3
require age >= 0, "나이는 0 이상이어야 함"
```

출력 (문제를 알림)

```
a.gnd:2: failure: 나이는 0 이상이어야 함
    2 | require age >= 0, "나이는 0 이상이어야 함"
    values here: age=-3
```

---

[← 이전: 날짜](22-date.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 추측 표시 →](24-guess.md)
