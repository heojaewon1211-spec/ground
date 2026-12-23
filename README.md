# Ground

Ground(근거)는 **AI가 쓰는 코드를 위해 만든 Python 기반 언어**입니다. 파일 확장자는 `.gnd`입니다.

AI를 만드는 언어가 아니라, **이미 있는 AI가 일을 더 정확하게 하도록 돕는 언어**입니다.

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

## 설치와 실행

**처음이라면 [시작하기](START.md)부터 보세요.** 프로그래밍을 몰라도 따라 할 수 있습니다.

Python이 있다면 이 저장소를 받은 폴더에서 설치합니다. Python 3.9 이상이 필요하고, 다른 패키지는 필요 없습니다.

```bash
pip install .
ground run 파일.gnd
```

설치하지 않고 저장소 폴더에서 `python3 -m groundlang run 파일.gnd`로 실행해도 됩니다.

| 명령 | 하는 일 |
|---|---|
| `ground run 파일.gnd` | 검사한 뒤 실행. `ground 파일.gnd`도 같음 |
| `ground run --strict 파일.gnd` | 추측이 결과에 나오면 종료 코드 3. 추측 값을 파일에 쓰거나 명령에 넘기면 멈춤 |
| `ground check 파일.gnd` | 실행하지 않고 모든 문제를 찾음. `--json`은 도구용 출력 |
| `ground test 파일.gnd` | 모든 `example` 실행 |
| `ground test --strong 파일.gnd` | 예제가 허술한 곳까지 찾음 |
| `ground needs 파일.gnd` | 어떤 파일, 명령, Python 함수를 쓰는지 미리 보여줌 |
| `ground fmt 파일.gnd` | 들여쓰기 정리 |
| `ground -c 'show 1 + 1'` | 짧은 코드 바로 실행 |
| `ground learn` | 초보자용 연습 8개 |
| `ground repl` | 한 줄씩 입력하며 써보기 |
| `ground guide` | AI에게 읽힐 한 페이지 문법서(영어) |

## 안전

파일 쓰기, 명령 실행, Python 호출은 허락 없이는 안 됩니다. 허락은 실행할 때 파일 이름 앞에 적습니다.

| 옵션 | 허락하는 것 |
|---|---|
| `--allow-write=결과,메모.txt` | 그 폴더와 파일에만 쓰기 |
| `--allow-run=git,"npm test"` | 그 말로 시작하는 명령만 실행 |
| `--allow-python=statistics` | 그 Python 모듈의 함수만 호출. `math`는 허락 없이 가능 |
| `--allow-read=자료` | 읽기도 그 폴더로 제한. 안 적으면 읽기는 자유 |
| `--allow-all` | 전부 허락 |

**막지 못하는 것**

- 허락한 명령이 하는 일. `--allow-run=python3`을 주면 그 명령은 무엇이든 할 수 있습니다.
- 파일과 환경 변수를 읽어 화면에 보여주는 일. 비밀 파일이 있으면 `--allow-read`로 좁히세요. 환경 변수는 좁힐 수 없습니다.
- 메모리나 시간을 많이 쓰는 일.

모르는 사람의 코드는 컨테이너처럼 분리된 곳에서 실행하세요.

## Claude에게 쓰게 하려면

`ground guide`의 내용을 읽으라고 하면 됩니다. 프로젝트의 `CLAUDE.md`에 이렇게 적어두면 매번 말하지 않아도 됩니다.

```
.gnd 파일을 쓰기 전에 `ground guide`를 실행해 읽는다. 쓴 뒤에는 `ground test 파일.gnd`로 확인한다.
```

## 어디에 쓰나

| 쓰는 곳 | 왜 Ground인가 |
|---|---|
| AI가 만드는 자동화 스크립트 | 파일이 없거나 명령이 실패하면 숨기지 않고 멈춤 |
| 견적, 환산처럼 가정이 섞인 계산 | 가정한 값이 어느 결과에 들어갔는지 표시됨 |
| 로그와 JSON 검사 | 결과가 잘리면 몇 줄이 빠졌는지 알려줌 |
| 코드 검사 도구와 Claude Code 훅 | 함수마다 예제가 있어 고친 뒤 바로 확인 가능 |

실제로 쓰이는 곳은 Claude Code 플러그인 [ground](https://github.com/heojaewon1211-spec/necessaries/tree/claude/confident-ramanujan-vb63oe)입니다. 이 플러그인의 검사 도구를 Ground로 작성했습니다. 플러그인에는 아직 이전 버전(0.1)이 들어 있습니다.

**맞지 않는 곳:** 웹사이트 화면, 게임, 아주 큰 데이터 계산. 화면을 만드는 기능이 없고, 순수한 Python보다 조금 느립니다.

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
| 9 | [값의 범위: `number 0..100`](grammar/09-range.md) | 숫자가 있어야 할 범위를 적습니다 |
| 10 | [함수의 약속: `ensures`](grammar/10-ensures.md) | 함수가 돌려주는 값이 항상 지켜야 할 조건을 적습니다 |
| 11 | [부작용 표시: `effect`](grammar/11-effect.md) | 파일, 명령, 출력을 다루는 함수에는 `effect`를 붙입니다 |
| 12 | [짧은 함수: `->`](grammar/12-lambda.md) | 이름 없는 한 줄짜리 함수입니다 |
| 13 | [이어 넘기기: `\|>`](grammar/13-pipe.md) | 왼쪽 값을 오른쪽 함수의 첫째 인자로 넘깁니다 |
| 14 | [글자 찾기: `find`, `match`](grammar/14-pattern.md) | `find`는 글자의 위치를, `match`는 정규식에 맞는 부분을 찾습니다 |
| 15 | [점으로 부르기: `x.f()`](grammar/15-dot.md) | `x.f(a)`는 `f(x, a)`와 같습니다 |
| 16 | [목록: `[ ]`](grammar/16-list.md) | 값을 순서대로 담습니다 |
| 17 | [맵: `{ }`](grammar/17-map.md) | 이름을 붙여 값을 담습니다 |
| 18 | [실패 처리: `??`, `try`, `require`](grammar/18-failure.md) | 없는 파일이나 없는 키는 "실패"이고, 처리하지 않으면 프로그램이 멈춥니다 |
| 19 | [추측 표시: `guess`, `because`](grammar/19-guess.md) | 확인하지 않은 값이라는 표시를 붙입니다 |
| 20 | [추측이 따라가는 범위](grammar/20-guess-flow.md) | 추측으로 갈라진 조건, 반복, 파일 저장까지 표시가 따라갑니다 |
| 21 | [추측 확정: `settle`, `by`](grammar/21-settle.md) | 증거를 대고 추측 표시를 없앱니다 |
| 22 | [연산자](grammar/22-operators.md) | 계산, 비교, 논리 연산자입니다 |
| 23 | [파일 나누기: `use`](grammar/23-use.md) | 옆에 있는 다른 `.gnd` 파일의 함수와 `let` 값을 가져옵니다 |
| 24 | [파일과 명령: `read`, `write`, `run`](grammar/24-system.md) | 파일을 읽고 쓰고, 다른 프로그램을 실행합니다 |
| 25 | [실패한 명령: `run`, `run_status`](grammar/25-run-status.md) | `run`은 명령이 실패하면 프로그램을 멈춥니다 |
| 26 | [권한: `--allow-write`, `--allow-run`, `--allow-python`](grammar/26-allow.md) | 파일 쓰기, 명령 실행, Python 호출은 실행하는 사람이 허락해야 합니다 |
| 27 | [Python 부르기: `python`](grammar/27-python.md) | Python에 있는 함수를 그대로 부릅니다 |
| 28 | [다른 언어의 말을 썼을 때](grammar/28-other-words.md) | `print`, `None`, `append`처럼 다른 언어에서 쓰는 말을 쓰면, Ground에서는 어떻게 적는지 알려줍니다 |
| 29 | [주석: `#`](grammar/29-comment.md) | `#` 뒤는 실행하지 않습니다 |

## 내장 함수

**어디서나 쓰는 함수**

| 분류 | 함수 |
|---|---|
| 글자 | `len` `text` `trim` `lower` `upper` `lines` `split` `join` `replace` `find` `starts` `ends` `repeat` `slice` |
| 패턴 | `match` `match_all` `match_replace` `escape` `glob_match` |
| 숫자 | `number` `abs` `round` `range` `sum` `min` `max` |
| 목록 | `push` `map` `filter` `any` `all` `sort` `unique` `reverse` |
| 맵 | `keys` `values` `has` |
| 기타 | `kind` `hash` `json_parse` `json_text` `seconds` `basename` `dirname` `path_join` `relative` |

**`effect` 함수와 파일 맨 바깥에서만 쓰는 함수**

| 분류 | 함수 |
|---|---|
| 파일 | `read` `write` `exists` `is_file` `files` `read_jsonl` `mtime` `size` `absolute` |
| 시스템 | `run` `run_status` `env` `args` `stdin` `cwd` `home` `now` `exit` |
| Python | `python` |

키워드 전체: `ensures` `fn` `effect` `example` `is` `fails` `end` `let` `var` `if` `then` `elif` `else` `for` `in` `while` `upto` `return` `break` `continue` `show` `require` `use` `and` `or` `not` `matches` `guess` `because` `settle` `by` `try` `true` `false` `none`

## 버전 0.5에서 달라진 점

[비교 시험](study)에서 드러난 약점을 고쳤고, Anthropic의 증명 언어 [Rattle](https://github.com/anthropics/rattle)에서 "함수의 약속"이라는 생각을 가져왔습니다.

- **실패한 명령은 멈춥니다.** `run`은 명령이 실패하면 실패합니다. 종료 코드를 직접 보려면 `run_status`를 씁니다. **0.4까지 `run(...).code`를 쓰던 코드는 고쳐야 합니다.**
- **값의 범위:** `number 0..100`처럼 적습니다. 인자, 결과, `let`, `var`에 쓸 수 있습니다.
- **함수의 약속:** `ensures result >= 0`처럼 적으면 `ground test`가 입력 수백 개로 깨뜨려 봅니다. Rattle과 달리 **증명은 아닙니다.** 작은 정수 범위는 빠짐없이 확인합니다.
- `ground needs`가 프로그램이 기대는 추측도 보여줍니다.
- 문법서에 "읽은 자료를 의심하라"를 추가했습니다.
- `x ?? guess 80 because "..."`를 괄호 없이 쓸 수 있고, `require`의 메시지는 생략할 수 있습니다.

## 버전 0.4에서 달라진 점

- 권한: 위의 "안전"을 보세요. **0.3까지의 프로그램이 파일을 쓰거나 명령을 실행한다면 이제 옵션이 필요합니다.**
- `guess`를 쓰는 프로그램에서 추측이 닿지 않는 반복문과 함수는 Python으로 바꿔 실행합니다.
- 시작할 때 꼭 필요한 것만 불러옵니다.

| | 0.3 | 0.4 |
|---|---|---|
| 한 줄짜리 프로그램 (Python 자체 시작이 약 0.011초) | 0.022초 | 0.015초 |
| `guess`가 있는 프로그램의 30만 번 반복 | 0.75초 | 0.05초 |
| `guess`가 있는 프로그램의 함수 2만 8천 번 호출 | 0.26초 | 0.02초 |

추측이 직접 섞인 계산은 하나하나 따라가야 해서 여전히 느립니다.

## 버전 0.3에서 달라진 점

Python에서 온 단어는 Python과 같은 뜻으로만 씁니다. 뜻이 다르면 AI가 오류 없이 틀린 답을 만들기 때문입니다.

- `find(s, "a")`는 위치를 돌려주고, 없으면 -1입니다. 0.2의 `find`(정규식)는 `match`가 됐습니다.
- 정규식 함수는 `match`, `match_all`, `match_replace`이고, 대상 글자가 먼저 옵니다. 0.2의 `find_all`, `sub`는 없어졌고, 쓰면 새 이름을 알려줍니다.
- `max(a, b)`, `min(a, b)`, 빈칸으로 나누는 `split(s)`
- `example`을 함수 밖에 써도 됩니다. 부르는 함수를 찾아 연결합니다.
- 블록을 여는 줄 끝의 `:`과 `then`을 허용합니다.

## 버전 0.2에서 달라진 점

| | 0.1 | 0.2 |
|---|---|---|
| 30만 번 반복 | 0.48초 | 0.03초 |
| 함수 2만 8천 번 호출 | 0.19초 | 0.03초 |
| 글자와 맵 6만 번 처리 | 0.40초 | 0.10초 |
| 작은 AI(Claude Haiku)가 문법서만 읽고 한 번에 맞힌 과제 | 24개 중 15개 | 24개 중 21개 |

시간은 프로그램 시작까지 포함한 값입니다. AI 시험은 언어를 고칠 때 쓰지 않은 과제 8개를 3번씩 풀게 한 것입니다. 표본이 작으니 대략의 경향으로만 보세요.

- 다른 언어의 습관 허용: `s.trim()`, `xs[1:3]`, `n += 1`, `7 // 2`, 내장 함수와 같은 변수 이름
- 인자의 종류, 기본값, 이름 붙인 인자
- 종류가 틀린 계산과 비교를 실행 전에 발견
- 추측 표시가 조건문, 반복, 파일 저장까지 따라감
- `test --strong`, `fmt`, `repl`, `-c`, `check --json`

## 만드는 사람을 위해

```bash
python3 -m unittest discover -s tests     # 전체 테스트
python3 tests/fuzz.py 5000                # 무작위 프로그램으로 두 실행 방식 비교
python3 tests/build_docs.py               # README와 grammar/ 다시 만들기
```

- `groundlang/compiler.py`는 Ground를 Python 코드로 바꿔 실행합니다.
- `groundlang/hot.py`는 `guess`를 쓰는 프로그램에서 추측이 닿지 않는 부분을 찾아 Python으로 실행합니다.
- `groundlang/trial.py`는 `ensures`를 깨뜨리는 입력을 찾습니다.
- `groundlang/permit.py`는 권한을 검사합니다.
- `groundlang/machine.py`는 `guess`를 쓰는 프로그램을 실행하고, 컴파일러가 맞는지 확인하는 기준이기도 합니다.
- README를 고치려면 `tests/README.template.md`를 고친 뒤 `build_docs.py`를 실행하세요.
