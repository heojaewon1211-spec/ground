# Ground

Ground(근거)는 **AI가 쓰는 코드를 위해 만든 Python 기반 언어**입니다. 파일 확장자는 `.gnd`입니다.

AI는 확인하지 않은 값을 사실처럼 쓰고, 실패를 조용히 넘기고, 테스트 없는 함수를 만들곤 합니다. Ground는 그런 코드를 언어 규칙으로 막거나 눈에 보이게 합니다.

```
fn total(price, count)
  example total(100, 3) is 300
  return price * count
end total

let rate = guess 1400 because "오늘 환율을 확인하지 않음"
show "합계: {total(20, 2) * rate}원"
```

```
합계: 56000원  [guess 1]

This output rests on guesses:
  [guess 1] 1400 at a.gnd:6: 오늘 환율을 확인하지 않음
```

## 어디에 쓰나

| 쓰는 곳 | 왜 Ground인가 |
|---|---|
| AI가 만드는 자동화 스크립트 | 파일이 없거나 명령이 실패하면 숨기지 않고 멈춤 |
| 견적, 환산처럼 가정이 섞인 계산 | 가정한 값이 어느 결과에 들어갔는지 표시됨 |
| 로그와 JSON 검사 | 결과가 잘리면 몇 줄이 빠졌는지 알려줌 |
| 코드 검사 도구와 Claude Code 훅 | 함수마다 예제가 있어 고친 뒤 바로 확인 가능 |

실제로 쓰이는 곳은 Claude Code 플러그인 [ground](https://github.com/heojaewon1211-spec/necessaries)입니다. 이 플러그인의 검사 도구 10개를 Ground로 작성했습니다.

**맞지 않는 곳:** 웹사이트 화면, 게임, 큰 데이터 계산. 화면을 만드는 기능이 없고, Python 위에서 해석하며 실행하므로 Python보다 느립니다.

## 실행하기

Python 3.9 이상이 필요합니다. 실행 프로그램은 아직 이 저장소가 아니라 [necessaries의 작업 브랜치](https://github.com/heojaewon1211-spec/necessaries/tree/claude/confident-ramanujan-vb63oe/plugins/ground/lang)에 있습니다.

```bash
git clone -b claude/confident-ramanujan-vb63oe https://github.com/heojaewon1211-spec/necessaries
python3 necessaries/plugins/ground/lang/ground.py run 파일.gnd
```

| 명령 | 하는 일 |
|---|---|
| `run 파일.gnd` | 검사한 뒤 실행 |
| `run --strict 파일.gnd` | 결과가 추측에 기대면 종료 코드 3 |
| `check 파일.gnd` | 실행하지 않고 검사만 |
| `test 파일.gnd` | 모든 `example` 실행 |
| `guide` | AI에게 읽힐 한 페이지 문법서(영어) 출력 |

## 문법 하나씩 보기

파일 하나에 문법 하나를 설명합니다. 예제의 출력은 모두 실제로 실행해서 얻은 것입니다.

| | 문법 | 설명 |
|---|---|---|
| 1 | [값 만들기: `let`, `var`](grammar/01-let-var.md) | `let`은 바꿀 수 없는 값, `var`는 바꿀 수 있는 값을 만듭니다 |
| 2 | [값의 종류](grammar/02-types.md) | 숫자, 글자, 참/거짓, 없음, 목록, 맵이 있습니다 |
| 3 | [글자: `"..."`, `'...'`](grammar/03-text.md) | 큰따옴표 안의 `{ }`에는 식을 넣을 수 있습니다 |
| 4 | [출력: `show`, `upto`](grammar/04-show.md) | 값을 화면에 출력합니다 |
| 5 | [조건: `if`, `elif`, `else`](grammar/05-if.md) | 조건에 따라 다른 일을 합니다 |
| 6 | [반복: `for`](grammar/06-for.md) | 목록이나 맵을 하나씩 돌면서 반복합니다 |
| 7 | [제한이 있는 반복: `while`, `upto`](grammar/07-while.md) | 조건이 참인 동안 반복합니다 |
| 8 | [함수: `fn`, `example`, `return`](grammar/08-fn.md) | 함수를 만듭니다 |
| 9 | [부작용 표시: `effect`](grammar/09-effect.md) | 파일, 명령, 출력을 다루는 함수에는 `effect`를 붙입니다 |
| 10 | [짧은 함수: `->`](grammar/10-lambda.md) | 이름 없는 한 줄짜리 함수입니다 |
| 11 | [이어 넘기기: `\|>`](grammar/11-pipe.md) | 왼쪽 값을 오른쪽 함수의 첫째 인자로 넘깁니다 |
| 12 | [목록: `[ ]`](grammar/12-list.md) | 값을 순서대로 담습니다 |
| 13 | [맵: `{ }`](grammar/13-map.md) | 이름을 붙여 값을 담습니다 |
| 14 | [실패 처리: `??`, `try`, `require`](grammar/14-failure.md) | 없는 파일이나 없는 키는 "실패"이고, 처리하지 않으면 프로그램이 멈춥니다 |
| 15 | [추측 표시: `guess`, `because`](grammar/15-guess.md) | 확인하지 않은 값이라는 표시를 붙입니다 |
| 16 | [추측 확정: `settle`, `by`](grammar/16-settle.md) | 증거를 대고 추측 표시를 없앱니다 |
| 17 | [연산자](grammar/17-operators.md) | 계산, 비교, 논리 연산자입니다 |
| 18 | [파일 나누기: `use`](grammar/18-use.md) | 옆에 있는 다른 `.gnd` 파일의 함수와 `let` 값을 가져옵니다 |
| 19 | [파일과 명령: `read`, `write`, `run`](grammar/19-system.md) | 파일을 읽고 쓰고, 다른 프로그램을 실행합니다 |
| 20 | [Python 부르기: `python`](grammar/20-python.md) | Python에 있는 함수를 그대로 부릅니다 |
| 21 | [주석: `#`](grammar/21-comment.md) | `#` 뒤는 실행하지 않습니다 |
