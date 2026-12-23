# 추측이 따라가는 범위

추측으로 갈라진 조건, 반복, 파일 저장까지 표시가 따라갑니다.

## 언제 쓰나

추측 때문에 결과가 달라질 수 있는 곳을 놓치지 않기 위해서입니다. 한 가지 예외가 있습니다. 이름이 두 개인 목록을 추측에 따라 바꾸면, 그때 쓴 이름에만 표시가 붙습니다.

선택되지 않은 가지의 값에도 표시가 붙습니다. 추측이 달랐다면 바뀌었을 값이기 때문입니다.

```
let members = guess 5 because "인원 미확정"
var room = "작은 방"
if members > 10
  room = "큰 방"
end if
show room
```

출력

```
작은 방  [guess 1]

This output rests on guesses:
  [guess 1] 5 at a.gnd:1: 인원 미확정
```

파일에 저장한 추측도 알려줍니다.

```
let members = guess 5 because "인원 미확정"
write("plan.txt", "{members}명")
show "저장함"
```

출력

```
저장함

This output rests on guesses:
  [guess 1] 5 at a.gnd:1: 인원 미확정
```

---

[← 이전: 추측 표시](17-guess.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 추측 확정 →](19-settle.md)
