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
| `ground learn` | 초보자용 연습 9개 |
| `ground repl` | 한 줄씩 입력하며 써보기 |
| `ground guide` | AI에게 읽힐 한 페이지 문법서(영어) |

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
| 그냥 Python | 60번 중 51번 | **115 토큰** |
| Python + "실패를 숨기지 마라" 같은 규칙 | 60번 중 12번 | 1662 토큰 |
| Ground 1.5 | 60번 중 **5번** | 648 토큰 |

작은 시험이고, 앞선 시험에서는 규칙 쪽이 더 나았습니다. 대략의 경향으로만 보세요.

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
| 숫자 | `number` `abs` `round` `range` `sum` `min` `max` |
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
