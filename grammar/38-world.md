# 파일과 명령을 쓰는 함수의 예제: `with`, `shows`

`effect` 함수의 예제에 가짜 파일, 명령, 날짜를 줍니다.

## 언제 쓰나

진짜 파일이나 인터넷 없이 `ground test`로 확인할 때 씁니다. 예제는 새로 만든 빈 폴더에서 돌고, 그 밖의 파일은 읽지도 쓰지도 못합니다. 적지 않은 명령이나 날짜를 쓰면 멈추고 무엇을 적을지 알려줍니다.

파일을 주고, 화면에 나온 것을 확인합니다. 결과를 볼 때는 `is`, 출력을 볼 때는 `shows`, 실패해야 하면 `fails`입니다.

```
fn report(path) effect
  example report("seats.csv") shows "free: 2" with {"seats.csv": "row,state\n1,free\n2,free\n3,sold"}
  example report("seats.csv") fails with {"seats.csv": "row,state\n1,fre"}
  let rows = read_csv(path) as [{row: int, state: "free" | "sold"}]
  show "free: {count(rows, r -> r.state == "free")}"
end report
```

출력

```
a.gnd: 2 example(s) passed, 0 failed
```

`$ `로 시작하면 명령의 출력입니다. 실패하는 명령은 `{code: 1, err: "까닭"}`입니다.

```
fn branch() effect
  example branch() is "main" with {"$ git branch": "main\n"}
  example branch() fails with {"$ git branch": {code: 1, err: "저장소가 아님"}}
  return trim(run(["git", "branch"]).out)
end branch
```

출력

```
a.gnd: 2 example(s) passed, 0 failed
```

날짜는 `today`, 시계는 `now`, 입력은 `stdin`, 인자는 `args`, 환경 변수는 `"$이름"`, 웹 주소는 주소 그대로 적습니다.

```
fn days_old(born: date) effect
  example days_old("2026-04-01") is 30 with {today: "2026-05-01"}
  return days_between(born, today())
end days_old
```

출력

```
a.gnd: 1 example(s) passed, 0 failed
```

빠뜨리면 알려줍니다.

```
fn greet() effect
  example greet() shows "안녕"
  show "안녕 {today()}"
end greet
```

출력 (문제를 알림)

```
a.gnd:2: example: error: the example does not say what `today()` is (line 3)
    2 | example greet() shows "안녕"
    fix: add `with {today: "2026-05-01"}`
a.gnd: 0 example(s) passed, 1 failed
```

---

[← 이전: 저절로 나눠서 하기](37-share.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 동시에 기다리기 →](39-together.md)
