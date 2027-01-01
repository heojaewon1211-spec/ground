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

설치하지 않고 저장소 폴더의 `bin/ground 파일.gnd`로 실행해도 됩니다. Mac과 Linux에서는 이 방법이 가장 빨리 시작합니다. Windows에서는 `python -m groundlang run 파일.gnd`입니다.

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
| `ground learn` | 초보자용 연습 9개 |
| `ground repl` | 한 줄씩 입력하며 써보기 |
| `ground guide` | AI에게 읽힐 짧은 문법서(영어). `ground guide all`은 전체 |
| `ground python 파일.gnd` | 실제로 실행되는 Python 코드를 보여줌. 뒤에 `결과.py`를 적으면 Ground 없이 Python만으로 도는 파일을 만듦 |
| `ground build 파일.gnd` | Ground도 Python도 없이 도는 120KB짜리 프로그램을 만듦. 수와 목록만 쓰는 프로그램에 되고, 만들 때 [Blood](grammar/40-blood.md)가 필요함 |

## 속도

같은 일을 하는 프로그램 41개를 Python과 Ground로 평범하게 적고, 시작부터 끝까지 걸린 시간을 쟀습니다. 코어 4개인 Linux, Python 3.13, `bin/ground`로 잰 결과이고 단위는 ms입니다.

| 프로그램 | Python | Ground | 빠른 쪽 |
|---|---|---|---|
| 한 줄 출력 (`hello`) | 9.5 | 8.1 | **Ground** 1.17배 |
| 300만 번 반복 (`loop`) | 134.5 | 116.5 | **Ground** 1.15배 |
| 자신을 두 번 부르는 함수 (`fib`) | 26.4 | 8.6 | **Ground** 3.07배 |
| 단어 30만 개 세기 (`words`) | 60.4 | 49.0 | **Ground** 1.23배 |
| 표 10만 줄 읽기 (`table`) | 103.6 | 86.7 | **Ground** 1.19배 |
| JSON 6만 개 묶기 (`json`) | 55.1 | 50.0 | **Ground** 1.10배 |
| 소수 찾기 (`sieve`) | 56.7 | 54.1 | **Ground** 1.05배 |
| 로그 6만 줄 분석 (`log`) | 50.5 | 46.0 | **Ground** 1.10배 |
| 글자 다루기 (`text`) | 32.8 | 25.7 | **Ground** 1.28배 |
| 15만 개 고르고 정렬 (`sort`) | 67.5 | 60.9 | **Ground** 1.11배 |
| 행렬 곱 (`grid`) | 34.0 | 29.3 | **Ground** 1.16배 |
| 자리 바꾸기 정렬 (`bubble`) | 35.8 | 32.0 | **Ground** 1.12배 |
| 길 찾기 (`maze`) | 40.8 | 36.3 | **Ground** 1.12배 |
| 소수점 계산 (`orbit`) | 38.6 | 36.2 | **Ground** 1.07배 |
| 글의 단어 세기 (`prose`) | 58.8 | 39.2 | **Ground** 1.50배 |
| 표로 달마다 요약 (`report`) | 115.8 | 103.0 | **Ground** 1.12배 |
| 조건 반복 (`collatz`) | 67.0 | 40.0 | **Ground** 1.68배 (병렬) |
| 미로 200개 풀기 (`mazes`) | 332.9 | 118.3 | **Ground** 2.81배 (병렬) |

나머지 23개(생명 게임, 배낭 문제, 암호, 계산기, 최단 거리, 여왕 놓기, 힙 등)는 [study/speed/fresh](study/speed/fresh)에 있습니다. 12개는 10% 넘게 빠르고, 둘(`queue`, `roman`)은 차이가 1%보다 작고, 나머지는 1~9% 빠릅니다.

**[Blood](https://github.com/anomalyco/blood)가 있으면** 계산하는 부분을 저절로 기계어로 바꿉니다([설명](grammar/40-blood.md)). 위 표와 다른 날, 같은 컴퓨터에서 쟀습니다(ms).

| 프로그램 | Python | Ground | Ground + Blood | `ground build`로 만든 것 |
|---|---|---|---|---|
| 300만 번 반복 (`loop`) | 160.7 | 145.6 | 17.6 | **3.0** |
| 조건 반복 (`collatz`) | 75.3 | 42.1 | 16.1 | **3.0** |
| 미로 200개 풀기 (`mazes`) | 390.7 | 122.0 | 53.8 | **37.2** |
| 소수 찾기 (`sieve`) | 64.9 | 64.3 | 26.6 | **14.4** |
| 행렬 곱 (`grid`) | 36.8 | 36.2 | 20.3 | **3.1** |
| 생명 게임 (`life`) | 109.4 | 106.0 | 23.4 | **5.5** |
| 배낭 문제 (`sack`) | 92.5 | 81.5 | 25.4 | **8.4** |
| 단어 세기 (`words`) | 69.8 | 58.7 | 58.7 | 안 됨 |
| 한 줄 출력 (`hello`) | 11.2 | 12.4 | 12.1 | **1.1** |

글자, 맵, 표를 다루는 부분은 바뀌지 않아서 `words`처럼 그대로입니다. Ground는 0.5MB이고 만든 프로그램은 120KB쯤이지만, Blood는 설치하면 240MB이고 clang도 필요합니다. 그래서 필수가 아닙니다. 만든 프로그램은 Blood 없이 돕니다.

- **41개 중 39개는 Ground가 빠르고 둘은 비겼습니다.** 다만 몇 % 차이는 다시 재면 순서가 바뀔 수도 있는 크기입니다.
- **미로의 큰 차이는 코어 4개를 함께 쓰기 때문입니다.** 순수 함수를 목록의 값마다 부르면 Ground가 알아서 나눠 계산합니다([설명](grammar/37-share.md)). Python도 `multiprocessing`을 손으로 붙이면 이렇게 됩니다. Linux에서만 되고, 코어 하나만 쓰면 미로는 Python과 같습니다(둘 다 320ms).
- **`fib`의 큰 차이는 계산이 빨라서가 아닙니다.** 자신을 두 번 넘게 부르는 순수 함수의 답을 Ground가 기억하기 때문입니다. Python에서도 `functools.cache`를 붙이면 됩니다.
- 시작할 때 Python은 `site`와 `os`를 부르고, Ground는 필요할 때만 부릅니다. 그 차이가 1.5ms쯤이고, 작은 프로그램일수록 크게 보입니다.
- 표와 JSON은 Ground만 값을 확인하며 읽습니다. 그런데도 더 빠릅니다.
- 둘째 실행부터의 시간입니다. 첫 실행은 검사와 번역 때문에 3~30ms 더 걸립니다. 번역한 것은 `~/.cache/ground`에 두고, 파일이 바뀌면 다시 만듭니다. `GROUND_CACHE=off`로 끌 수 있습니다.
- `pip`으로 설치하면 시작이 1~2ms 늦고, 다운로드한 단독 프로그램은 스스로 압축을 푸느라 시작에 0.2초쯤 걸립니다.
- `guess`를 쓰는 프로그램은 추측을 따라가야 해서 이보다 느립니다.

직접 재려면 `python3 study/speed/run.py`를 실행하세요.

**조심할 점:** 41개 모두 Ground를 고치면서 본 프로그램입니다. 새로 쓴 23개는 처음 쟀을 때 14개가 Python보다 느렸고, 그것을 보고 고쳤습니다. 큰 수정 뒤에 새로 쓴 마지막 6개는 처음에 넷이 빠르고 둘이 2~5% 느렸습니다. 처음 보는 프로그램에서는 질 수도 있습니다.

**왜 빠른가:** 실행 전에 프로그램 전체를 보고 값의 종류를 알아냅니다. 알아낸 곳에서는 확인을 빼고, 모르는 곳에서만 확인합니다. 메모리 정리도 덜 자주 합니다.

## 안전

파일 쓰기, 명령 실행, 인터넷, Python 호출은 허락 없이는 안 됩니다. 허락은 실행할 때 파일 이름 앞에 적습니다.

| 옵션 | 허락하는 것 |
|---|---|
| `--allow-write=결과,메모.txt` | 그 폴더와 파일에만 쓰기 |
| `--allow-run=git,"npm test"` | 그 말로 시작하는 명령만 실행 |
| `--allow-net=api.example.com` | 그 주소로만 인터넷 연결. `*.example.com`은 그 아래 전부 |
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

## 정말 도움이 되나

AI에게 작은 프로그램을 쓰게 한 뒤 망가진 자료를 넣어 봤습니다. AI가 처음 보는 과제입니다. 자세한 내용과 한계는 [study](study)에 있습니다.

| | 조용히 틀린 답 | 한 번에 맞힘 | AI가 쓴 양 | AI가 쓴 시간 | 프로그램 길이 |
|---|---|---|---|---|---|
| 그냥 Python | 72번 중 66번 | **72번** | 111 토큰 | **1.0초** | 206자 |
| Python, "바로 써라" | 72번 중 68번 | 70번 | **102 토큰** | 1.3초 | 162자 |
| Python + "실패를 숨기지 마라" 같은 규칙 | 72번 중 11번 | 68번 | 1522 토큰 | 7.4초 | 1621자 |
| Ground (짧은 문법서) | 72번 중 **0번** | 68번 | 118 토큰 | 1.3초 | **126자** |

가장 최근인 10차 시험입니다(Haiku와 Sonnet, 네 칸 모두 결국 72번 다 풀었습니다). **Ground는 한 번도 조용히 틀리지 않았고, AI가 쓴 양은 그냥 Python과 거의 같습니다. 한 번에 맞힌 횟수와 시간은 그냥 Python이 조금 낫습니다.** 문법서를 읽는 1000토큰쯤은 따로 듭니다. 과제와 문법서의 예제를 같은 사람이 만들어 서로 닮았고 시험도 작으니, 대략의 경향으로만 보세요. 앞 시험에서는 조용한 실수가 5~12번 있었습니다.

## 어디에 쓰나

| 쓰는 곳 | 왜 Ground인가 |
|---|---|
| AI가 만드는 자동화 스크립트 | 파일이 없거나 명령이 실패하면 숨기지 않고 멈춤 |
| 견적, 환산처럼 가정이 섞인 계산 | 가정한 값이 어느 결과에 들어갔는지 표시됨 |
| 표(CSV)와 JSON 계산 | 자료의 모양을 한 줄로 적으면, 망가진 자료에서 틀린 답을 내지 않고 멈춤 |
| 로그와 JSON 검사 | 결과가 잘리면 몇 줄이 빠졌는지 알려줌 |
| 코드 검사 도구와 Claude Code 훅 | 함수마다 예제가 있어 고친 뒤 바로 확인 가능 |

실제로 쓰이는 곳은 Claude Code 플러그인 [ground](https://github.com/heojaewon1211-spec/necessaries/tree/main/plugins/ground)입니다. 이 플러그인의 검사 도구를 Ground로 작성했습니다.

**맞지 않는 곳:** 웹사이트 화면, 게임, 아주 큰 데이터 계산. 화면을 만드는 기능이 없고, NumPy 같은 도구를 쓰는 Python보다 느립니다.

## 문법 하나씩 보기

파일 하나에 문법 하나를 설명합니다. 예제의 출력은 모두 실제로 실행해서 얻은 것입니다.

**다 외울 필요가 없습니다.** 먼저 볼 것만 알면 대부분의 짧은 프로그램을 쓸 수 있습니다.

### 먼저 볼 것

| | 문법 | 설명 |
|---|---|---|
@CORE@

### 필요할 때 볼 것

| | 문법 | 설명 |
|---|---|---|
@MORE@

### 같은 뜻의 다른 표기

Python 습관대로 써도 되게 하느라 표기가 둘인 것이 있습니다. 뜻이 같습니다. 새로 쓸 때는 왼쪽을 권합니다.

| 권하는 것 | 같은 뜻 |
|---|---|
| `if c then a else b` | `a if c else b` |
| `map(xs, x -> f(x))`, `filter(xs, x -> x > 0)` | `[f(x) for x in xs if x > 0]` |
| `f(x)` | `x.f()`, `x \|> f` |
| `xs[1:3]` | `slice(xs, 1, 3)` |
| `true` `false` `none` | `True` `False` `None` |

### 문법이 너무 많은가

키워드는 36개로 Python(35개)과 비슷하고, 내장 함수는 81개로 Python의 기본 함수(75개)보다 조금 많습니다. 대신 Python에서 `import`로 불러야 하는 CSV, JSON, 정규식, 날짜, 파일 찾기가 그 안에 다 들어 있습니다. AI가 시험에서 쓴 프로그램 390개에서 `while` `settle` `reverse` `repeat` `glob_match` `relative` `csv_parse` `csv_text` `group_by` `count_by` `add_days` `fetch` `today`는 한 번도 나오지 않았습니다. 그래서 AI가 읽는 짧은 문법서에는 넣지 않았습니다. 지우면 이미 쓴 프로그램이 멈추므로 언어에서는 빼지 않았습니다.

## 내장 함수

**어디서나 쓰는 함수**

| 분류 | 함수 |
|---|---|
| 글자 | `len` `text` `trim` `lower` `upper` `lines` `split` `join` `replace` `find` `starts` `ends` `repeat` `slice` |
| 패턴 | `match` `match_all` `match_replace` `escape` `glob_match` |
| 숫자 | `number` `abs` `round` `range` `sum` `count` `min` `max` |
| 목록 | `push` `map` `filter` `any` `all` `sort` `unique` `reverse` |
| 하나 고르기 | `only` `max_by` `min_by` `key_by` |
| 맵 | `keys` `values` `has` `group_by` `count_by` |
| 날짜 | `add_days` `days_between` `weekday` `seconds` |
| 기타 | `kind` `hash` `json_parse` `json_text` `csv_parse` `csv_text` `basename` `dirname` `path_join` `relative` |

**`effect` 함수와 파일 맨 바깥에서만 쓰는 함수**

| 분류 | 함수 |
|---|---|
| 파일 | `read` `read_json` `read_csv` `write` `exists` `is_file` `files` `read_jsonl` `mtime` `size` `absolute` |
| 시스템 | `run` `run_status` `env` `args` `stdin` `cwd` `home` `now` `today` `exit` |
| 인터넷 | `fetch` |
| Python | `python` |

키워드 전체: `as` `ensures` `fn` `effect` `example` `is` `fails` `end` `let` `var` `if` `then` `elif` `else` `for` `in` `while` `upto` `return` `break` `continue` `show` `require` `use` `and` `or` `not` `matches` `guess` `because` `settle` `by` `try` `true` `false` `none`

버전마다 달라진 점은 [CHANGELOG.md](CHANGELOG.md)에 있습니다.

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
