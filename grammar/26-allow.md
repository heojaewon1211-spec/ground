# 권한: `--allow-write`, `--allow-run`, `--allow-python`

파일 쓰기, 명령 실행, Python 호출은 실행하는 사람이 허락해야 합니다. 프로그램이 스스로 허락할 수는 없습니다.

## 언제 쓰나

AI가 만든 프로그램이 엉뚱한 파일을 고치거나 모르는 명령을 실행하는 일을 막습니다.

허락하지 않은 일이 있으면 시작하지 않습니다.

```
write("report.txt", "안녕")
let r = run(["git", "--version"])
show starts(r.out, "git version")
```

출력 (문제를 알림)

```
a.gnd:1: permission: writing `report.txt` is not allowed
    1 | write("report.txt", "안녕")
    fix: if the user agrees, put --allow-write=report.txt before the file name: `ground run --allow-write=... FILE`
a.gnd:2: permission: running `git --version` is not allowed
    2 | let r = run(["git", "--version"])
    fix: if the user agrees, put --allow-run=git before the file name: `ground run --allow-run=... FILE`
2 problem(s); nothing was run
```

`ground needs 파일.gnd`는 무엇을 쓰는지 미리 보여줍니다.

```
write("report.txt", "안녕")
let r = run(["git", "--version"])
show starts(r.out, "git version")
```

출력

```
write   report.txt   (a.gnd:1)
run     git --version   (a.gnd:2)

To allow all of it: ground run --allow-write=report.txt --allow-run=git a.gnd
```

허락하고 실행합니다. 이 예제는 `ground run --allow-write=report.txt --allow-run=git a.gnd`로 실행했고, 옵션은 파일 이름 앞에 둡니다.

```
write("report.txt", "안녕")
let r = run(["git", "--version"])
show starts(r.out, "git version")
```

출력

```
true
```

실행 중에 정해지는 경로도 검사합니다. `try`나 `??`로 넘어갈 수 없습니다. 이 예제는 `--allow-write=out`으로 실행했습니다.

```
let name = "../secret"
let r = try write("out/{name}.txt", "x")
show r.ok
```

출력 (문제를 알림)

```
a.gnd:2: permission: writing `out/../secret.txt` is not allowed
    2 | let r = try write("out/{name}.txt", "x")
    fix: if the user agrees, put --allow-write=out/../secret.txt before the file name: `ground run --allow-write=... FILE`
    values here: name="../secret"
```

---

[← 이전: 실패한 명령](25-run-status.md) | [목차](../README.md#문법-하나씩-보기) | [다음: Python 부르기 →](27-python.md)
