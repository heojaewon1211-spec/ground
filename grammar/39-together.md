# 동시에 기다리기: `together`

목록의 항목마다 함수를 부르되, 모두 동시에 합니다. 결과는 목록의 순서대로입니다.

## 언제 쓰나

웹 주소나 명령 여러 개를 기다릴 때 씁니다. 0.3초 걸리는 명령 여섯 개가 1.8초가 아니라 0.3초쯤에 끝납니다. 하나가 실패하면 전체가 실패하고, 이미 시작한 것은 끝날 때까지 기다립니다. 한 번에 16개까지입니다. 계산만 하는 일은 [저절로 나눠지므로](37-share.md) 필요 없습니다.

## 기본 사용

```
fn sizes(paths) effect
  example sizes(["a.txt", "b.txt"]) is [1, 3] with {"a.txt": "x", "b.txt": "xyz"}
  return together(paths, p -> len(read(p)))
end sizes
```

출력

```
a.gnd: 1 example(s) passed, 0 failed
```

---

[← 이전: 파일과 명령을 쓰는 함수의 예제](38-world.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 기계어로 계산하기 →](40-blood.md)
