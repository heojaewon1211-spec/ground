# 파일 나누기: `use`

옆에 있는 다른 `.gnd` 파일의 함수와 `let` 값을 가져옵니다.

## 언제 쓰나

여러 프로그램이 같은 함수를 쓸 때 씁니다. 아래 예는 같은 폴더에 `lib.gnd`가 있을 때입니다.

`lib.gnd`

```
let LIMIT = 21

fn double(n)
  example double(2) is 4
  return n * 2
end double
```

## `lib.gnd`를 가져와 쓰기

```
use "lib.gnd"
show double(LIMIT)
```

출력

```
42
```

---

[← 이전: 연산자](17-operators.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 파일과 명령 →](19-system.md)
