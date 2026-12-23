# 인터넷: `fetch`

주소에 있는 글자를 가져옵니다. 서버가 오류로 답하면 실패합니다.

## 언제 쓰나

`--allow-net=주소`로 허락한 곳만 갈 수 있습니다. 다른 곳으로 넘겨 보내는 주소도 막습니다. 보낼 때는 `fetch(url, {method: "POST", body: {name: "민수"}})`처럼 씁니다.

허락이 없으면 실행하지 않습니다.

```
let rates = json_parse(fetch("https://example.com/rates.json"))
show rates
```

출력 (문제를 알림)

```
a.gnd:1: permission: fetching from `example.com` is not allowed
    1 | let rates = json_parse(fetch("https://example.com/rates.json"))
    fix: if the user agrees, put --allow-net=example.com before the file name: `ground run --allow-net=... FILE`
1 problem(s); nothing was run
```

---

[← 이전: 권한](30-allow.md) | [목차](../README.md#문법-하나씩-보기) | [다음: Python 부르기 →](32-python.md)
