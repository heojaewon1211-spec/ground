# 글자에서 값 꺼내기: `number '...'`, `{...} '...'`

숫자나 맵의 종류 뒤에 정규식을 붙이면, 그 모양의 글자에서 값을 꺼내면서 확인합니다.

## 언제 쓰나

`tom 4.5 kg`처럼 한 줄에 값이 섞여 있는 파일이나 명령 출력을 읽을 때 씁니다. 글자 전체가 그 모양이어야 하고, 다르면 멈춥니다. 꺼낼 곳을 `( )`로 묶습니다. 맵은 칸마다 `( )` 하나씩, 적은 순서대로 들어갑니다.

## 숫자 꺼내기

```
let kg = ["tom 4.5 kg", "ann 3 kg"] as [number 0..20 '\S+ (\S+) kg']
show sum(kg)
```

출력

```
7.5
```

## 여러 값을 한꺼번에

```
let disks = lines("root used 41%\ndata used 87%") as [{name: text, used: int 0..100} '(\S+) used (\d+)%']
show max_by(disks, d -> d.used).name
```

출력

```
data
```

표의 칸에도 쓸 수 있습니다. 묶음이 없으면 글자 안의 하나뿐인 숫자를 꺼냅니다.

```
show csv_parse("name,weight\n감,3 kg\n배,4 kg") as [{name: text, weight: number 'kg$'}]
```

출력

```
{"name": "감", "weight": 3}
{"name": "배", "weight": 4}
```

모양이 다르거나 범위를 벗어나면 멈춥니다.

```
show ["4.5 kg", "3 lb"] as [number 0.. '(\S+) kg']
```

출력 (문제를 알림)

```
a.gnd:1: failure: item 2 must be number 0.. '(\S+) kg', got "3 lb"
    1 | show ["4.5 kg", "3 lb"] as [number 0.. '(\S+) kg']
```

---

[← 이전: 읽으면서 확인하기](10-as.md) | [목차](../README.md#문법-하나씩-보기) | [다음: 자료의 모양 →](12-shape.md)
