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
| `ground guide` | AI에게 읽힐 한 페이지 문법서(영어) |

## 속도

같은 일을 하는 프로그램 17개를 Python과 Ground로 평범하게 적고, 시작부터 끝까지 걸린 시간을 쟀습니다. Linux, Python 3.13, `bin/ground`로 잰 결과이고 단위는 ms입니다.

| 프로그램 | Python | Ground | 빠른 쪽 |
|---|---|---|---|
| 한 줄 출력 (`hello`) | 10.2 | 10.0 | **Ground** 1.02배 |
| 300만 번 반복 (`loop`) | 134.3 | 132.7 | **Ground** 1.01배 |
| 자신을 두 번 부르는 함수 (`fib`) | 26.9 | 10.3 | **Ground** 2.61배 |
| 단어 30만 개 세기 (`words`) | 60.7 | 52.0 | **Ground** 1.17배 |
| 표 10만 줄 읽기 (`table`) | 103.2 | 87.2 | **Ground** 1.18배 |
| JSON 6만 개 묶기 (`json`) | 53.6 | 55.3 | Python 1.03배 |
| 소수 찾기 (`sieve`) | 56.4 | 54.7 | **Ground** 1.03배 |
| 로그 6만 줄 분석 (`log`) | 49.7 | 50.1 | Python 1.01배 |
| 글자 다루기 (`text`) | 32.4 | 27.3 | **Ground** 1.18배 |
| 15만 개 고르고 정렬 (`sort`) | 68.3 | 64.1 | **Ground** 1.07배 |
| 행렬 곱 (`grid`) | 33.6 | 32.7 | **Ground** 1.03배 |
| 자리 바꾸기 정렬 (`bubble`) | 35.0 | 35.7 | Python 1.02배 |
| 길 찾기 (`maze`) | 39.1 | 37.3 | **Ground** 1.05배 |
| 소수점 계산 (`orbit`) | 38.1 | 36.2 | **Ground** 1.05배 |
| 글의 단어 세기 (`prose`) | 55.9 | 39.4 | **Ground** 1.42배 |
| 표로 달마다 요약 (`report`) | 111.9 | 101.3 | **Ground** 1.10배 |
| 조건 반복 (`collatz`) | 66.3 | 69.5 | Python 1.05배 |

- **6개는 Ground가 10% 넘게 빠르고, 나머지 11개는 7% 안쪽으로 사실상 비깁니다.** 그 11개 중 4개는 Python이 1~5% 빠릅니다. 10% 넘게 지는 것은 없습니다.
- **`fib`의 큰 차이는 계산이 빨라서가 아닙니다.** 자신을 두 번 넘게 부르는 순수 함수의 답을 Ground가 기억하기 때문입니다. Python에서도 `functools.cache`를 붙이면 됩니다.
- 표와 JSON은 Ground만 값을 확인하며 읽습니다. 그런데도 느리지 않습니다.
- 둘째 실행부터의 시간입니다. 첫 실행은 검사와 번역 때문에 3~10ms 더 걸립니다. 번역한 것은 `~/.cache/ground`에 두고, 파일이 바뀌면 다시 만듭니다. `GROUND_CACHE=off`로 끌 수 있습니다.
- `pip`으로 설치하면 시작이 1~2ms 늦고, 다운로드한 단독 프로그램은 스스로 압축을 푸느라 시작에 0.2초쯤 걸립니다.
- `guess`를 쓰는 프로그램은 추측을 따라가야 해서 이보다 느립니다.

직접 재려면 `python3 study/speed/run.py`를 실행하세요. 처음 11개는 Ground를 고치며 본 프로그램이고, 뒤의 6개는 그 다음에 새로 쓴 것입니다. 새로 쓴 6개는 처음에 1승 5패였고, 그 결과를 보고 다시 고쳤습니다.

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

| | 조용히 틀린 답 | AI가 쓴 양 |
|---|---|---|
| 그냥 Python | 60번 중 60번 | **128 토큰** |
| Python + "실패를 숨기지 마라" 같은 규칙 | 60번 중 **9번** | 1629 토큰 |
| Ground 1.5 | 60번 중 12번 | 534 토큰 |

가장 최근인 6차 시험입니다. 작은 시험이라 대략의 경향으로만 보세요. "Python + 규칙"과 Ground는 시험마다 앞뒤가 바뀝니다. 한 번에 맞힌 비율은 Python과 Ground가 같았습니다(60/60).

## 어디에 쓰나

| 쓰는 곳 | 왜 Ground인가 |
|---|---|
| AI가 만드는 자동화 스크립트 | 파일이 없거나 명령이 실패하면 숨기지 않고 멈춤 |
| 견적, 환산처럼 가정이 섞인 계산 | 가정한 값이 어느 결과에 들어갔는지 표시됨 |
| 표(CSV)와 JSON 계산 | 자료의 모양을 한 줄로 적으면, 망가진 자료에서 틀린 답을 내지 않고 멈춤 |
| 로그와 JSON 검사 | 결과가 잘리면 몇 줄이 빠졌는지 알려줌 |
| 코드 검사 도구와 Claude Code 훅 | 함수마다 예제가 있어 고친 뒤 바로 확인 가능 |

실제로 쓰이는 곳은 Claude Code 플러그인 [ground](https://github.com/heojaewon1211-spec/necessaries/tree/main/plugins/ground)입니다. 이 플러그인의 검사 도구를 Ground로 작성했습니다.

**맞지 않는 곳:** 웹사이트 화면, 게임, 아주 큰 데이터 계산. 화면을 만드는 기능이 없고, 순수한 Python보다 조금 느립니다.

## 문법 하나씩 보기

파일 하나에 문법 하나를 설명합니다. 예제의 출력은 모두 실제로 실행해서 얻은 것입니다.

| | 문법 | 설명 |
|---|---|---|
@ROWS@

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
