# 기계어로 계산하기: Blood

[Blood](https://github.com/anomalyco/blood)가 컴퓨터에 있으면, 숫자와 목록을 계산하는 부분을 Ground가 저절로 기계어로 바꿉니다.

## 언제 쓰나

따로 적을 것은 없습니다. 계산이 오래 걸리는 프로그램이면 첫 실행이 도는 동안 뒤에서 만들고, 다 되면 그때부터 씁니다. 결과와 오류 문장은 그대로입니다. 64비트를 넘는 수처럼 기계어가 못 하는 일이 생기면 그 부분만 Python으로 다시 합니다. Blood가 없으면 지금까지처럼 돕니다. `GROUND_BLOOD=/경로/blood`로 위치를 알리고, `GROUND_BLOOD=off`로 끕니다. Linux와 macOS용이고, Linux에서 시험했습니다.

`ground build 파일.gnd`는 Ground도 Python도 없이 도는 프로그램을 만듭니다. 크기는 120KB쯤이고 시작은 1ms입니다. 수, 참거짓, 그것들의 목록, `show`만 쓰는 프로그램에 됩니다. 만든 프로그램은 못 하는 일을 만나면 계속하지 않고 멈춥니다. 까닭은 `ground run`이 알려줍니다.

기본 사용. 평소처럼 적으면 됩니다.

```
fn steps(start: int)
  example steps(6) is 8
  var n = start
  var count = 0
  while n != 1 upto 1000
    n = if n % 2 == 0 then n // 2 else 3 * n + 1
    count += 1
  end while
  return count
end steps

show sum(range(1, 3000), n -> steps(n))
```

출력

```
215015
```

64비트를 넘어도 답은 정확합니다.

```
fn power(n: int)
  example power(3) is 27
  var out = 1
  for i in range(n)
    out *= 3
  end for
  return out
end power

show power(50)
```

출력

```
717897987691852588770249
```

---

[← 이전: 동시에 기다리기](39-together.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 주석 →](41-comment.md)
