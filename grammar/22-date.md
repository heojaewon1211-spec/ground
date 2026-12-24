# 날짜: `today`, `add_days`, `days_between`

날짜는 `2026-12-31`처럼 적은 글자입니다.

## 언제 쓰나

없는 날짜(2월 30일)는 실패합니다.

## 기본 사용

```
show add_days("2024-02-28", 2)
show days_between("2026-12-25", "2027-01-01")
show weekday("2026-12-25")
```

출력

```
2024-03-01
7
friday
```

## 없는 날짜

```
show add_days("2026-02-30", 1)
```

출력 (문제를 알림)

```
a.gnd:1: failure: add_days: '2026-02-30' is not a date like 2026-12-31
    1 | show add_days("2026-02-30", 1)
```

---

[← 이전: 하나만 고르기](21-pick.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 실패 처리 →](23-failure.md)
