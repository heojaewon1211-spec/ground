# 부작용 표시: `effect`

파일, 명령, 출력을 다루는 함수에는 `effect`를 붙입니다.

## 언제 쓰나

함수 첫 줄만 봐도 바깥을 건드리는지 알 수 있습니다. `effect` 함수의 예제는 [가짜 자료로](38-world.md) 돌립니다.

## 기본 사용

```
fn greet(name) effect
  show "안녕, {name}"
end greet

greet("민수")
```

출력

```
안녕, 민수
```

표시 없이 출력하면 막습니다.

```
fn greet(name)
  example greet("a") is none
  show name
end greet
```

출력 (문제를 알림)

```
a.gnd:3: effect: `show` is an effect, but `greet` is pure
    3 | show name
    fix: write `fn greet(...) effect`, or pass the data in as a parameter
1 problem(s); nothing was run
```

---

[← 이전: 함수의 약속](13-ensures.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 짧은 함수 →](15-lambda.md)
