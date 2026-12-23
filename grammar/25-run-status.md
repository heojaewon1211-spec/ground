# 실패한 명령: `run`, `run_status`

`run`은 명령이 실패하면 프로그램을 멈춥니다. `run_status`는 멈추지 않고 종료 코드를 줍니다.

## 언제 쓰나

실패한 명령이 남긴 반쪽짜리 결과를 진짜로 믿는 일을 막습니다. 종료 코드 자체가 답일 때만 `run_status`를 씁니다.

실패하면 멈춥니다. 이 예제는 `--allow-run=sh`로 실행했습니다.

```
let r = run(["sh", "-c", "echo 3; echo 연결 끊김 >&2; exit 1"])
show number(trim(r.out)) * 2
```

출력 (문제를 알림)

```
a.gnd:1: failure: `sh -c echo 3; echo 연결 끊김 >&2; exit 1` ended with code 1: 연결 끊김
    1 | let r = run(["sh", "-c", "echo 3; echo 연결 끊김 >&2; exit 1"])
    fix: when that code is an answer and not a failure, use `run_status(...)`, which gives {code, out, err}
```

종료 코드를 직접 봅니다. 이 예제도 `--allow-run=sh`로 실행했습니다.

```
let r = run_status(["sh", "-c", "exit 3"])
show "종료 코드 {r.code}"
```

출력

```
종료 코드 3
```

---

[← 이전: 파일과 명령](24-system.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 권한 →](26-allow.md)
