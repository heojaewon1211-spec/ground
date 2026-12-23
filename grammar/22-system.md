# 파일과 명령: `read`, `write`, `run`

파일을 읽고 쓰고, 다른 프로그램을 실행합니다.

## 언제 쓰나

자동화 스크립트에 씁니다. `run`은 명령을 목록으로 받아 셸을 거치지 않으므로, 이름에 공백이나 특수문자가 있어도 안전합니다.

파일 쓰기와 명령 실행은 허락이 필요합니다. 이 예제는 `ground run --allow-write=memo.txt --allow-run=echo a.gnd`로 실행했습니다.

```
write("memo.txt", "첫 줄\n둘째 줄")
show lines(read("memo.txt"))
let r = run(["echo", "안녕"])
show "코드 {r.code}: {trim(r.out)}"
```

출력

```
첫 줄
둘째 줄
코드 0: 안녕
```

---

[← 이전: 파일 나누기](21-use.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 권한 →](23-allow.md)
