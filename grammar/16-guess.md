# 추측 표시: `guess`, `because`

확인하지 않은 값이라는 표시를 붙입니다. 이유를 꼭 적어야 합니다.

## 언제 쓰나

Ground의 핵심 기능입니다. 추측으로 계산한 값에도 표시가 따라가서, 결과를 읽는 사람이 무엇을 믿으면 안 되는지 알 수 있습니다. `run --strict`로 실행하면 추측이 섞인 결과를 종료 코드 3으로 알리고, 추측 값을 파일에 쓰는 것은 거부합니다.

## 표시가 계산을 따라감

```
let rate = guess 1400 because "오늘 환율을 확인하지 않음"
let price = 20 * rate
show "가격: {price}원"
show "배송비: 3000원"
```

출력

```
가격: 28000원  [guess 1]
배송비: 3000원

This output rests on guesses:
  [guess 1] 1400 at a.gnd:1: 오늘 환율을 확인하지 않음
```

---

[← 이전: 실패 처리](15-failure.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 추측이 따라가는 범위 →](17-guess-flow.md)
