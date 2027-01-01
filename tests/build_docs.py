"""Builds README.md and grammar/ by running every example. --check only compares.
Usage: python3 tests/build_docs.py [--check]"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = {}


def ground(cwd, *args):
    r = subprocess.run([sys.executable, "-m", "groundlang", *args], cwd=cwd, env={**os.environ, "PYTHONPATH": ROOT}, capture_output=True, text=True, encoding="utf-8")
    return r.returncode, (r.stdout + r.stderr).rstrip()


P = []


def page(slug, title, what, where, *parts):
    """Each part is (heading, code, command)."""
    P.append((slug, title, what, where, parts))


page('let-var','값 만들기: `let`, `var`','`let`은 바꿀 수 없는 값, `var`는 바꿀 수 있는 값을 만듭니다.','대부분은 `let`을 씁니다. 개수를 세거나 합계를 쌓을 때만 `var`를 씁니다.',
('기본 사용','let name = "민수"\nvar count = 0\ncount = count + 1\ncount += 10\nshow "{name}: {count}"','run'),
('내장 함수와 같은 이름도 쓸 수 있습니다. 괄호를 붙이면 함수, 안 붙이면 내 값입니다.','let lines = lines("가\\n나")\nshow len(lines)','run'),
('`let`을 바꾸려고 하면 실행 전에 막고 고치는 법을 알려줍니다.','let a = 1\na = 2','run'))
page('types','값의 종류','숫자, 글자, 참/거짓, 없음, 목록, 맵이 있습니다. `kind(x)`로 종류를 확인합니다.','다른 종류끼리는 비교하거나 더할 수 없습니다. 조용히 틀린 결과가 나오는 일을 막기 위해서입니다.',
('종류 확인','show kind(3)\nshow kind("글자")\nshow kind(true)\nshow kind(none)\nshow kind([1, 2])\nshow kind({a: 1})','run'),
('다른 종류를 비교하면 실행 전에 알려줍니다.','show "1" == 1','run'),
('글자를 숫자로 바꾸려면 `number`를 씁니다.','show number("1") == 1','run'))
page('text','글자: `"..."`, `\'...\'`','큰따옴표 안의 `{ }`에는 식을 넣을 수 있습니다. 작은따옴표는 적힌 그대로의 글자입니다.','출력 문장은 큰따옴표로, 정규식은 작은따옴표로 씁니다.',
('식 넣기','let n = 3\nshow "사과 {n}개, 두 배는 {n * 2}개"','run'),
('중괄호를 그대로 쓰려면 `\\{`로 적습니다. `{}`와 작은따옴표 안의 중괄호는 그대로 글자입니다.','show "\\{그대로\\}"\nshow \'{그대로}\'\nshow "{}"','run'))
page('show','출력: `show`, `upto`','값을 화면에 출력합니다. 목록은 한 줄에 하나씩 나옵니다.','`upto`로 줄 수를 제한하면 몇 줄이 생략됐는지 반드시 표시합니다. 적지 않으면 200줄까지 나옵니다.',
('줄 수 제한','show "시작"\nshow range(100) upto 3','run'))
page('if','조건: `if`, `elif`, `else`','조건에 따라 다른 일을 합니다. `end if`로 닫습니다.','조건은 반드시 참이나 거짓이어야 합니다. 목록이 비었는지는 `len(xs) > 0`처럼 분명하게 적습니다.',
('여러 갈래','let score = 75\nif score >= 90\n  show "A"\nelif score >= 70\n  show "B"\nelse\n  show "C"\nend if','run'),
('값을 고를 때는 한 줄짜리 `if ... then ... else ...`를 씁니다.','let n = -5\nlet s = if n > 0 then "양수" else "양수 아님"\nshow s','run'),
('참/거짓이 아니면 실행 전에 알려줍니다.','let xs = [1]\nif xs\n  show "있음"\nend if','run'))
page('for','반복: `for`','목록이나 맵을 하나씩 돌면서 반복합니다. `end for`로 닫습니다.','목록에 이름을 두 개 쓰면 순서와 값, 맵에 쓰면 키와 값을 받습니다.',
('목록과 맵','for x in ["가", "나"]\n  show x\nend for\nfor i, x in ["가", "나"]\n  show "{i}번: {x}"\nend for\nfor name, age in {민수: 10, 지우: 12}\n  show "{name} {age}살"\nend for','run'),
('`continue`는 이번 차례를 건너뛰고, `break`는 반복을 끝냅니다.','for n in range(10)\n  if n == 1\n    continue\n  end if\n  if n == 4\n    break\n  end if\n  show n\nend for','run'))
page('while','제한이 있는 반복: `while`, `upto`','조건이 참인 동안 반복합니다. 최대 횟수를 `upto`로 꼭 적어야 합니다.','끝나지 않는 반복을 막습니다. 한도를 넘으면 조용히 끝나지 않고 오류로 알립니다.',
('기본 사용','var n = 1\nwhile n < 50 upto 100\n  n = n * 2\nend while\nshow n','run'),
('한도를 넘은 경우','var n = 1\nwhile n > 0 upto 5\n  n = n + 1\nend while','run'))
page('fn','함수: `fn`, `example`, `return`','함수를 만듭니다. `end 함수이름`으로 닫습니다. 계산만 하는 함수에는 `example`이 하나 이상 있어야 합니다.','`example`은 설명서이면서 테스트입니다. `ground test 파일.gnd`로 모두 실행합니다. 실패해야 하는 경우는 `fails`로 적습니다.',
('함수와 예제','fn add(a, b)\n  example add(1, 2) is 3\n  example add("가", "나") is "가나"\n  return a + b\nend add\n\nshow add(10, 20)','run'),
('테스트 실행. 둘째 예제는 일부러 틀리게 적었습니다.','fn half(n)\n  example half(4) is 2.0\n  example half(6) is 2.0\n  example number("글자") fails\n  return n / 2\nend half','test'),
('인자의 종류와 기본값을 적을 수 있고, 부를 때 이름을 붙일 수 있습니다.','fn price(won: number, tax: number = 0, unit: text = "원") -> text\n  example price(100) is "100원"\n  return "{won + tax}{unit}"\nend price\n\nshow price(1000)\nshow price(1000, unit: " KRW", tax: 100)','run'),
('예제는 함수 밖에 써도 됩니다.','example half(4) is 2\nfn half(n)\n  return n / 2\nend half\n\nshow half(10)','test'),
('종류가 틀리면 실행 전에 알려줍니다.','fn double(n: number)\n  example double(2) is 4\n  return n * 2\nend double\n\nshow double("2")','run'),
('`test --strong`은 코드를 조금씩 망가뜨려 보고, 예제가 못 알아채는 실수를 찾아줍니다.','fn adult(age)\n  example adult(30) is true\n  return age > 18\nend adult','test --strong'),
('예제가 없으면 실행되지 않습니다.','fn add(a, b)\n  return a + b\nend add\nshow add(1, 2)','run'))
page('range','값의 범위: `number 0..100`','숫자가 있어야 할 범위를 적습니다. 벗어나면 멈춥니다.','파일에서 읽은 값이 말이 안 될 때(할인율 250%, 나이 -3) 그대로 계산하는 일을 막습니다. `0..`은 0 이상, `..100`은 100 이하입니다.',
('기본 사용','let percent: number 0..100 = number("25")\nshow 200 - 200 * percent / 100','run'),
('범위를 벗어나면 멈춥니다.','let percent: number 0..100 = number("250")\nshow 200 - 200 * percent / 100','run'),
('바뀌는 값에도 계속 적용됩니다.','var stock: number 0.. = 2\nstock -= 1\nshow stock\nstock -= 5','run'))
page('as','읽으면서 확인하기: `as`','값을 정한 종류로 바꾸면서 확인합니다. 맞지 않으면 멈춥니다.','파일, 명령, 사용자에게서 온 값은 글자이거나 엉뚱할 수 있습니다. `as`는 글자를 숫자로 바꾸고 범위까지 한 번에 봅니다. 종류는 `text` `number` `int`(정수) `bool` `date` `time`과 `"예" | "아니오"`처럼 정해진 글자를 쓸 수 있습니다.',
('기본 사용','show ("25" as number 0..100) * 2\nshow "2026-12-31" as date\nshow ["1", "2"] as [int]\nshow "red" as "red" | "blue"','run'),
('맞지 않으면 어디가 왜 틀렸는지 말하고 멈춥니다.','show ["3", "7", "x"] as [int]','run'),
('`??`와 `try`로 다룰 수 있습니다.','show ("250" as number 0..100) ?? "범위 밖"','run'),
('글자의 모양도 적을 수 있습니다. 글자 전체가 정규식에 맞아야 합니다.','show ["a@x.org", "error 500"] as [text \'\\S+@\\S+\']','run'),
('`let` 줄 끝에 `where`를 붙이면 값 전체가 지킬 규칙이 됩니다.','let shares = {쌀: 45, 콩: 30, 밀: 75} as {*: number 0..100} where sum(values(shares)) == 100\nshow keys(shares)','run'))
page('cut',"글자에서 값 꺼내기: `number '...'`, `{...} '...'`",'숫자나 맵의 종류 뒤에 정규식을 붙이면, 그 모양의 글자에서 값을 꺼내면서 확인합니다.','`tom 4.5 kg`처럼 한 줄에 값이 섞여 있는 파일이나 명령 출력을 읽을 때 씁니다. 글자 전체가 그 모양이어야 하고, 다르면 멈춥니다. 꺼낼 곳을 `( )`로 묶습니다. 맵은 칸마다 `( )` 하나씩, 적은 순서대로 들어갑니다.',
('숫자 꺼내기','let kg = ["tom 4.5 kg", "ann 3 kg"] as [number 0..20 \'\\S+ (\\S+) kg\']\nshow sum(kg)','run'),
('여러 값을 한꺼번에','let disks = lines("root used 41%\\ndata used 87%") as [{name: text, used: int 0..100} \'(\\S+) used (\\d+)%\']\nshow max_by(disks, d -> d.used).name','run'),
('표의 칸에도 쓸 수 있습니다. 묶음이 없으면 글자 안의 하나뿐인 숫자를 꺼냅니다.','show csv_parse("name,weight\\n감,3 kg\\n배,4 kg") as [{name: text, weight: number \'kg$\'}]','run'),
('모양이 다르거나 범위를 벗어나면 멈춥니다.','show ["4.5 kg", "3 lb"] as [number 0.. \'(\\S+) kg\']','run'))
page('shape','자료의 모양: `shape`','표나 JSON에 어떤 칸이 있고 각 칸에 무엇이 들어가는지 한 줄로 적습니다.','자료가 바뀌거나 망가졌을 때 조용히 틀린 답을 내는 일을 막습니다. 이름은 대문자로 시작하고, 없어도 되는 칸은 `?`를 붙입니다.',
('CSV 읽기','shape Row = {name: text, hours: number 0..80, memo: text?}\n\nlet rows = read_csv("hours.csv") as [Row]\nshow sum(map(rows, r -> r.hours))','run'),
('값이 이상하면 몇 번째 자료의 어느 칸인지 알려줍니다.','shape Row = {name: text, hours: number 0..80}\n\nlet rows = csv_parse("name,hours\\n민수,8\\n지우,-20\\n") as [Row]\nshow sum(map(rows, r -> r.hours))','run'),
('칸 이름을 잘못 쓰면 실행하기 전에 찾습니다.','shape Row = {name: text, hours: number 0..80}\n\nlet rows = read_csv("hours.csv") as [Row]\nshow map(rows, r -> r.huors)','run'),
('칸 사이의 관계는 `where`로 적습니다.','shape Trip = {start: date, end: date} where start <= end\n\nshow {start: "2026-05-01", end: "2026-05-11"} as Trip\nshow {start: "2026-05-11", end: "2026-05-01"} as Trip','run'),
('한 줄에 하나씩만 있어야 하는 자료는 `by`로 적습니다. 같은 것이 두 번 나오면 멈춥니다.','shape Stock = {item: text, count: int 0..}\n\nlet rows = csv_parse("item,count\\n펜,30\\n컵,5\\n펜,30\\n") as [Stock by item]\nshow sum(map(rows, r -> r.count))','run'),
('함수에도 씁니다.','shape Item = {name: text, price: number 0..}\n\nfn total(items: [Item]) -> number\n  example total([{name: "펜", price: 3}]) is 3\n  return sum(map(items, x -> x.price))\nend total\n\nshow total([{name: "가방", price: 40}, {name: "컵", price: 8}])','run'))
page('ensures','함수의 약속: `ensures`','함수가 돌려주는 값이 항상 지켜야 할 조건을 적습니다. `result`가 돌려주는 값입니다.','예제가 미처 생각하지 못한 입력에서 틀리는 함수를 찾습니다. `ground test`가 입력을 많이 만들어 약속을 깨뜨려 봅니다. 증명이 아니라 시험이므로, 못 찾았다고 완전히 맞다는 뜻은 아닙니다.',
('약속을 지키는 함수.','fn pay(price: number 0..50, percent: number 0..90) -> number\n  ensures result >= 0 and result <= price\n  example pay(50, 10) is 45\n  return price - price * percent / 100\nend pay','test'),
('예제는 통과하지만 약속을 어기는 함수를 찾아냅니다.','fn without_blank(xs: [text]) -> [text]\n  ensures "" not in result\n  example without_blank(["a", ""]) is ["a"]\n  return if len(xs) > 1 then filter(xs, x -> x != "") else xs\nend without_blank','test'),
('실행 중에도 확인합니다.','fn half(n: number) -> number\n  ensures result < n\n  example half(10) is 5\n  return n / 2\nend half\n\nshow half(-4)','run'))
page('effect','부작용 표시: `effect`','파일, 명령, 출력을 다루는 함수에는 `effect`를 붙입니다.','함수 첫 줄만 봐도 바깥을 건드리는지 알 수 있습니다. `effect` 함수의 예제는 [가짜 자료로](38-world.md) 돌립니다.',
('기본 사용','fn greet(name) effect\n  show "안녕, {name}"\nend greet\n\ngreet("민수")','run'),
('표시 없이 출력하면 막습니다.','fn greet(name)\n  example greet("a") is none\n  show name\nend greet','run'))
page('lambda','짧은 함수: `->`','이름 없는 한 줄짜리 함수입니다.','`map`, `filter`, `sort` 같은 함수에 넘길 때 씁니다.',
('기본 사용','show map([1, 2, 3], x -> x * 10)\nshow filter([1, 2, 3], x -> x > 1)\nlet add = (a, b) -> a + b\nshow add(2, 3)','run'))
page('pipe','이어 넘기기: `|>`','왼쪽 값을 오른쪽 함수의 첫째 인자로 넘깁니다. `x |> f(a)`는 `f(x, a)`와 같습니다.','여러 단계를 읽는 순서대로 적을 때 씁니다. 줄을 바꿔 이어 써도 됩니다.',
('기본 사용','let result = [3, 1, 2, 3]\n  |> unique()\n  |> sort()\n  |> map(x -> x * 10)\n  |> join(", ")\nshow result','run'))
page('pattern','글자 찾기: `find`, `match`','`find`는 글자의 위치를, `match`는 정규식에 맞는 부분을 찾습니다. 둘 다 찾을 대상이 먼저 옵니다.','정해진 글자를 찾을 때는 `find`, 숫자나 날짜처럼 모양으로 찾을 때는 `match`를 씁니다.',
('`find`는 Python처럼 위치를 주고, 없으면 -1입니다.','show find("hello", "l")\nshow find("hello", "z")','run'),
('`match`는 찾은 부분을 주고, 없으면 실패합니다.','let m = match("file12.txt", \'([a-z]+)(\\d+)\')\nshow m.text\nshow m.groups[1]\nshow match("file", \'\\d+\') ?? "숫자 없음"','run'),
('모두 찾기와 바꾸기','show match_all("a1 b22", \'\\d+\') |> map(m -> m.text)\nshow match_replace("a1 b22", \'\\d+\', "#")','run'),
('`find`에 정규식을 넣으면 알려줍니다.','show find("a1", \'\\d\')','run'))
page('dot','점으로 부르기: `x.f()`','`x.f(a)`는 `f(x, a)`와 같습니다.','다른 언어에서 쓰던 습관대로 적어도 됩니다. 짧게 이어 부를 때 편합니다.',
('기본 사용','show "  Hello ".trim().lower()\nshow [3, 1, 2].sort().len()','run'),
('맵에서는 괄호가 없으면 항목을 읽습니다.','let p = {name: "민수"}\nshow p.name\nshow p.len()','run'))
page('list','목록: `[ ]`','값을 순서대로 담습니다. 번호는 0부터이고 `-1`은 마지막입니다.','여러 값을 모으고 고르고 정렬할 때 씁니다. `push`는 목록 자체를 바꾸고, 나머지 함수는 새 목록을 돌려줍니다.',
('기본 사용','let xs = [5, 3, 8]\npush(xs, 1)\nshow xs[0]\nshow xs[-1]\nshow text(xs[1:3])\nshow len(xs)\nshow text(sort(xs))\nshow 8 in xs','run'))
page('map','맵: `{ }`','이름을 붙여 값을 담습니다.','설정이나 사람 정보처럼 항목이 여러 개인 값을 다룰 때 씁니다. 없는 이름을 읽으면 멈추고 비슷한 이름을 알려줍니다.',
('기본 사용','let p = {name: "민수", age: 10}\np.age = 11\np["사는 곳"] = "서울"\nshow p.name\nshow p["사는 곳"]\nshow text(keys(p))\nshow has(p, "phone")','run'),
('이름을 잘못 적은 경우','let p = {name: "민수"}\nshow p.nmae','run'))
page('pick','하나만 고르기: `only`, `max_by`, `key_by`','답이 하나로 정해지지 않으면 아무거나 고르지 않고 실패합니다.','같은 이름이 두 줄 있거나 1등이 둘일 때 조용히 하나를 고르는 실수를 막습니다.',
('기본 사용','let votes = {민수: 3, 지우: 5}\nshow max_by(keys(votes), n -> votes[n])\nshow only(filter([3, 8, 40], p -> p > 10))','run'),
('같은 것이 둘이면 멈춥니다.','let rows = [{item: "컵", price: 8}, {item: "컵", price: 11}]\nshow key_by(rows, r -> r.item).컵.price','run'),
('묶기와 세기','let words = ["가지", "감", "나비"]\nshow sum(words, w -> len(w))\nshow count(words, w -> len(w) == 2)\nshow group_by(words, w -> w[0])\nshow count_by(words, w -> len(w))','run'))
page('date','날짜: `today`, `add_days`, `days_between`','날짜는 `2026-12-31`처럼 적은 글자입니다.','없는 날짜(2월 30일)는 실패합니다.',
('기본 사용','show add_days("2024-02-28", 2)\nshow days_between("2026-12-25", "2027-01-01")\nshow weekday("2026-12-25")','run'),
('없는 날짜','show add_days("2026-02-30", 1)','run'))
page('failure','실패 처리: `??`, `try`, `require`','없는 파일이나 없는 키는 "실패"이고, 처리하지 않으면 프로그램이 멈춥니다.','`??`는 대신 쓸 값이 있을 때, `try`는 실패 이유를 보고 싶을 때, `require`는 조건이 맞는지 스스로 확인할 때 씁니다. 종류를 잘못 쓴 버그는 `??`로도 숨길 수 없습니다.',
('대신 쓸 값','show read("없는파일.txt") ?? "기본 내용"','run'),
('실패 이유 보기','let r = try number("abc")\nshow r.ok\nshow r.reason','run'),
('조건 확인','let age = -3\nrequire age >= 0, "나이는 0 이상이어야 함"','run'))
page('guess','추측 표시: `guess`, `because`','확인하지 않은 값이라는 표시를 붙입니다. 이유를 꼭 적어야 합니다.','Ground의 핵심 기능입니다. 추측으로 계산한 값에도 표시가 따라가서, 결과를 읽는 사람이 무엇을 믿으면 안 되는지 알 수 있습니다. `run --strict`로 실행하면 추측이 섞인 결과를 종료 코드 3으로 알리고, 추측 값을 파일에 쓰는 것은 거부합니다.',
('표시가 계산을 따라감','let rate = guess 1400 because "오늘 환율을 확인하지 않음"\nlet price = 20 * rate\nshow "가격: {price}원"\nshow "배송비: 3000원"','run'))
page('guess-flow','추측이 따라가는 범위','추측으로 갈라진 조건, 반복, 파일 저장까지 표시가 따라갑니다.','추측 때문에 결과가 달라질 수 있는 곳을 놓치지 않기 위해서입니다. 한 가지 예외가 있습니다. 이름이 두 개인 목록을 추측에 따라 바꾸면, 그때 쓴 이름에만 표시가 붙습니다.',
('선택되지 않은 가지의 값에도 표시가 붙습니다. 추측이 달랐다면 바뀌었을 값이기 때문입니다.','let members = guess 5 because "인원 미확정"\nvar room = "작은 방"\nif members > 10\n  room = "큰 방"\nend if\nshow room','run'),
('파일에 저장한 추측도 알려줍니다.','let members = guess 5 because "인원 미확정"\nwrite("plan.txt", "{members}명")\nshow "저장함"','run --allow-write=plan.txt'))
page('settle','추측 확정: `settle`, `by`','증거를 대고 추측 표시를 없앱니다.','값을 실제로 확인한 뒤에 씁니다. 증거가 비어 있으면 거부합니다. 증거가 맞는 내용인지까지 판단하지는 못합니다.',
('기본 사용','let rate = guess 1400 because "확인 전"\nlet checked = settle rate by "은행 고시 환율 1400원"\nshow 20 * checked','run'),
('증거가 없으면','let rate = guess 1400 because "확인 전"\nshow settle rate by ""','run'))
page('operators','연산자','계산, 비교, 논리 연산자입니다.','`and`, `or`, `not`은 글자로 씁니다. `n += 1`처럼 줄여 쓸 수 있습니다. 비교는 이어 쓸 수 없어서 `1 < x and x < 5`처럼 적습니다.',
('계산과 비교','show 7 + 2 * 3\nshow 7 / 2\nshow 7 // 2\nshow 7 % 2\nshow 3 != 4\nshow 1 < 2 and not false\nshow "a" not in ["b"]','run'),
('`matches`는 정규식과 맞는지 봅니다.','show "file12.txt" matches \'\\d+\'','run'))
page('use','파일 나누기: `use`','옆에 있는 다른 `.gnd` 파일의 함수와 `let` 값을 가져옵니다.','여러 프로그램이 같은 함수를 쓸 때 씁니다. 아래 예는 같은 폴더에 `lib.gnd`가 있을 때입니다.',
('`lib.gnd`를 가져와 쓰기','use "lib.gnd"\nshow double(LIMIT)','run'))
page('system','파일과 명령: `read`, `write`, `run`','파일을 읽고 쓰고, 다른 프로그램을 실행합니다.','자동화 스크립트에 씁니다. `run`은 명령을 목록으로 받아 셸을 거치지 않으므로, 이름에 공백이나 특수문자가 있어도 안전합니다.',
('파일 쓰기와 명령 실행은 허락이 필요합니다. 이 예제는 `ground run --allow-write=memo.txt --allow-run=echo a.gnd`로 실행했습니다.','write("memo.txt", "첫 줄\\n둘째 줄")\nshow lines(read("memo.txt"))\nlet r = run(["echo", "안녕"])\nshow trim(r.out)','run --allow-write=memo.txt --allow-run=echo'))
page('run-status','실패한 명령: `run`, `run_status`','`run`은 명령이 실패하면 프로그램을 멈춥니다. `run_status`는 멈추지 않고 종료 코드를 줍니다.','실패한 명령이 남긴 반쪽짜리 결과를 진짜로 믿는 일을 막습니다. 종료 코드 자체가 답일 때만 `run_status`를 씁니다.',
('실패하면 멈춥니다. 이 예제는 `--allow-run=sh`로 실행했습니다.','let r = run(["sh", "-c", "echo 3; echo 연결 끊김 >&2; exit 1"])\nshow number(trim(r.out)) * 2','run --allow-run=sh'),
('종료 코드를 직접 봅니다. 이 예제도 `--allow-run=sh`로 실행했습니다.','let r = run_status(["sh", "-c", "exit 3"])\nshow "종료 코드 {r.code}"','run --allow-run=sh'))
page('allow','권한: `--allow-write`, `--allow-run`, `--allow-python`','파일 쓰기, 명령 실행, Python 호출은 실행하는 사람이 허락해야 합니다. 프로그램이 스스로 허락할 수는 없습니다.','AI가 만든 프로그램이 엉뚱한 파일을 고치거나 모르는 명령을 실행하는 일을 막습니다.',
('허락하지 않은 일이 있으면 시작하지 않습니다.','write("report.txt", "안녕")\nlet r = run(["git", "--version"])\nshow starts(r.out, "git version")','run'),
('`ground needs 파일.gnd`는 무엇을 쓰는지 미리 보여줍니다.','write("report.txt", "안녕")\nlet r = run(["git", "--version"])\nshow starts(r.out, "git version")','needs'),
('허락하고 실행합니다. 이 예제는 `ground run --allow-write=report.txt --allow-run=git a.gnd`로 실행했고, 옵션은 파일 이름 앞에 둡니다.','write("report.txt", "안녕")\nlet r = run(["git", "--version"])\nshow starts(r.out, "git version")','run --allow-write=report.txt --allow-run=git'),
('실행 중에 정해지는 경로도 검사합니다. `try`나 `??`로 넘어갈 수 없습니다. 이 예제는 `--allow-write=out`으로 실행했습니다.','let name = "../secret"\nlet r = try write("out/{name}.txt", "x")\nshow r.ok','run --allow-write=out'))
page('fetch','인터넷: `fetch`','주소에 있는 글자를 가져옵니다. 서버가 오류로 답하면 실패합니다.','`--allow-net=주소`로 허락한 곳만 갈 수 있습니다. 다른 곳으로 넘겨 보내는 주소도 막습니다. 보낼 때는 `fetch(url, {method: "POST", body: {name: "민수"}})`처럼 씁니다.',
('허락이 없으면 실행하지 않습니다.','let rates = json_parse(fetch("https://example.com/rates.json"))\nshow rates','run'))
page('python','Python 부르기: `python`','Python에 있는 함수를 그대로 부릅니다.','Ground에 없는 기능이나 빠른 계산이 필요할 때 씁니다. 글자, 숫자, 목록, 맵을 돌려주는 함수만 됩니다.',
('기본 사용','show python("math.sqrt")(16)\nshow python("statistics.mean")([1, 2, 6])','run --allow-python=statistics'))
page('other-words','다른 언어의 말을 썼을 때','`print`, `append`, `null`처럼 다른 언어에서 쓰는 말을 쓰면, Ground에서는 어떻게 적는지 알려줍니다.','AI가 틀려도 한 번에 고칠 수 있게 하려는 기능입니다. 문제는 처음 하나만이 아니라 모두 보여줍니다.',
('한꺼번에 알려줍니다.','let xs = [1]\nxs.append(2)\nprint(xs)\nshow null','run'))
page('as-python','Python처럼 써도 되는 것','`[식 for x in 리스트 if 조건]`, `a if c else b`, `True`, `False`, `None`, `f"..."`, `s.startswith(p)`, `s.endswith(p)`, `s.strip()`, `int(x)`, `float(x)`, `str(x)`는 Python에서처럼 써도 됩니다. JavaScript의 `조건 ? a : b`, `!x`, `&&`, `||`도 알아듣습니다.','AI가 Python 버릇대로 써도 한 번에 돌아가게 하려는 것입니다. `[...]` 안의 `for`에는 이름을 하나만 쓸 수 있습니다.',
('기본 사용','let xs = [3, 1, 2]\nshow [x * 2 for x in xs if x > 1]\nshow "많음" if len(xs) > 2 else "적음"','run'),
('맵도 만들 수 있습니다.','show {w: len(w) for w in ["감", "바나나"]}','run'),
('`int(x)`는 숫자를 잘라내지 않습니다. 정수가 아니면 멈춥니다.','show int("7") + 1\nshow int(3.7)','run'),
('정규식의 묶음은 `.groups[0]`부터 셉니다. Python의 `.group(1)`도 되고, 묶음이 하나뿐일 때 `.groups[1]`이라고 써도 알아듣습니다.',"let line = \"고양이 4.5 kg\"\nshow match(line, '(\\S+) kg').groups[0]\nshow match(line, '(\\S+) kg').group(1)",'run'))
page('note','스스로 알리기: `note:`','프로그램이 예상한다고 적지 않은 일이 자료에서 일어나면, Ground가 묻지 않아도 알려줍니다.','따로 적을 것은 없습니다. 0보다 작을 수 없는 두 값을 뺐는데 음수가 나왔을 때와, `lines(read(...))`나 `lines(run([...]).out)`로 읽은 것이 비어 있을 때 알립니다. 프로그램은 멈추지 않고, 알림은 오류 출력(stderr)으로 나갑니다. 읽기가 비었다는 알림은 함수 밖에서만 나옵니다.',
('물통보다 많은 물','let tank = {capacity: 900, level: 6400} as {capacity: number 0.., level: number 0..}\nshow "남은 자리: {tank.capacity - tank.level}"','run'),
('음수여도 되면 종류를 적습니다. 그러면 알리지 않습니다.','let shop = {income: 500, cost: 700} as {income: number 0.., cost: number 0..}\nlet profit: number = shop.income - shop.cost\nshow "이익: {profit}"','run'),
('안 되면 `where`로 적습니다. 그러면 멈춥니다.','let tank = {capacity: 900, level: 6400} as {capacity: number 0.., level: number 0..} where level <= capacity\nshow "남은 자리: {tank.capacity - tank.level}"','run'))
page('share','저절로 나눠서 하기','목록의 항목마다 오래 걸리는 함수를 부르면, Ground가 컴퓨터의 여러 코어에 저절로 나눠 맡깁니다.','따로 적을 것은 없습니다. `map`, `filter`, `sum`, `count`, `max_by`, `min_by`, `group_by`, `count_by`, `[... for x in xs]`, `{k: v for x in xs}`에서 부르는 함수가 순수하고(`effect` 없음, 바깥의 것을 바꾸지 않음) 안에 반복이나 재귀가 있을 때입니다. 결과, 순서, 오류는 나누지 않았을 때와 똑같습니다. 30ms 넘게 남은 일만 나누므로 작은 일은 그냥 합니다. `GROUND_CORES=1`로 끄고, `GROUND_CORES=2`처럼 개수를 정할 수 있습니다. Linux에서만 나누고, Windows와 macOS에서는 차례로 합니다.',
('기본 사용. 200개의 답을 여러 코어가 나눠서 구합니다.','fn steps(start: int)\n  example steps(6) is 8\n  var n = start\n  var count = 0\n  while n != 1 upto 1000\n    n = if n % 2 == 0 then n // 2 else 3 * n + 1\n    count += 1\n  end while\n  return count\nend steps\n\nshow max([steps(n) for n in range(1, 200)])','run'),
('`effect`가 있는 함수는 나누지 않습니다. 순서가 중요하기 때문입니다.','fn hello(name) effect\n  show name\n  return len(name)\nend hello\n\nshow sum(map(["감", "사과"], n -> hello(n)))','run'))
page('world','파일과 명령을 쓰는 함수의 예제: `with`, `shows`','`effect` 함수의 예제에 가짜 파일, 명령, 날짜를 줍니다.','진짜 파일이나 인터넷 없이 `ground test`로 확인할 때 씁니다. 예제는 새로 만든 빈 폴더에서 돌고, 그 밖의 파일은 읽지도 쓰지도 못합니다. 적지 않은 명령이나 날짜를 쓰면 멈추고 무엇을 적을지 알려줍니다.',
('파일을 주고, 화면에 나온 것을 확인합니다. 결과를 볼 때는 `is`, 출력을 볼 때는 `shows`, 실패해야 하면 `fails`입니다.','fn report(path) effect\n  example report("seats.csv") shows "free: 2" with {"seats.csv": "row,state\\n1,free\\n2,free\\n3,sold"}\n  example report("seats.csv") fails with {"seats.csv": "row,state\\n1,fre"}\n  let rows = read_csv(path) as [{row: int, state: "free" | "sold"}]\n  show "free: {count(rows, r -> r.state == "free")}"\nend report','test'),
('`$ `로 시작하면 명령의 출력입니다. 실패하는 명령은 `{code: 1, err: "까닭"}`입니다.','fn branch() effect\n  example branch() is "main" with {"$ git branch": "main\\n"}\n  example branch() fails with {"$ git branch": {code: 1, err: "저장소가 아님"}}\n  return trim(run(["git", "branch"]).out)\nend branch','test'),
('날짜는 `today`, 시계는 `now`, 입력은 `stdin`, 인자는 `args`, 환경 변수는 `"$이름"`, 웹 주소는 주소 그대로 적습니다.','fn days_old(born: date) effect\n  example days_old("2026-04-01") is 30 with {today: "2026-05-01"}\n  return days_between(born, today())\nend days_old','test'),
('빠뜨리면 알려줍니다.','fn greet() effect\n  example greet() shows "안녕"\n  show "안녕 {today()}"\nend greet','test'))
page('together','동시에 기다리기: `together`','목록의 항목마다 함수를 부르되, 모두 동시에 합니다. 결과는 목록의 순서대로입니다.','웹 주소나 명령 여러 개를 기다릴 때 씁니다. 0.3초 걸리는 명령 여섯 개가 1.8초가 아니라 0.3초쯤에 끝납니다. 하나가 실패하면 전체가 실패하고, 이미 시작한 것은 끝날 때까지 기다립니다. 한 번에 16개까지입니다. 계산만 하는 일은 [저절로 나눠지므로](37-share.md) 필요 없습니다.',
('기본 사용','fn sizes(paths) effect\n  example sizes(["a.txt", "b.txt"]) is [1, 3] with {"a.txt": "x", "b.txt": "xyz"}\n  return together(paths, p -> len(read(p)))\nend sizes','test'))
page('blood','기계어로 계산하기: Blood','[Blood](https://github.com/anomalyco/blood)가 컴퓨터에 있으면, 숫자와 목록을 계산하는 부분을 Ground가 저절로 기계어로 바꿉니다.','따로 적을 것은 없습니다. 계산이 오래 걸리는 프로그램이면 첫 실행이 도는 동안 뒤에서 만들고, 다 되면 그때부터 씁니다. 결과와 오류 문장은 그대로입니다. 64비트를 넘는 수처럼 기계어가 못 하는 일이 생기면 그 부분만 Python으로 다시 합니다. Blood가 없으면 지금까지처럼 돕니다. `GROUND_BLOOD=/경로/blood`로 위치를 알리고, `GROUND_BLOOD=off`로 끕니다. Linux와 macOS용이고, Linux에서 시험했습니다.\n\n`ground build 파일.gnd`는 Ground도 Python도 없이 도는 프로그램을 만듭니다. 크기는 120KB쯤이고 시작은 1ms입니다. 수, 참거짓, 그것들의 목록, `show`만 쓰는 프로그램에 됩니다. 만든 프로그램은 못 하는 일을 만나면 계속하지 않고 멈춥니다. 까닭은 `ground run`이 알려줍니다.',
('기본 사용. 평소처럼 적으면 됩니다.','fn steps(start: int)\n  example steps(6) is 8\n  var n = start\n  var count = 0\n  while n != 1 upto 1000\n    n = if n % 2 == 0 then n // 2 else 3 * n + 1\n    count += 1\n  end while\n  return count\nend steps\n\nshow sum(range(1, 3000), n -> steps(n))','run'),
('64비트를 넘어도 답은 정확합니다.','fn power(n: int)\n  example power(3) is 27\n  var out = 1\n  for i in range(n)\n    out *= 3\n  end for\n  return out\nend power\n\nshow power(50)','run'))
page('comment','주석: `#`','`#` 뒤는 실행하지 않습니다.','코드만 봐서는 알 수 없는 이유를 적을 때 씁니다.',
('기본 사용','# 이 줄은 실행되지 않음\nshow "실행됨"  # 줄 끝에도 쓸 수 있음','run'))

LIB = 'let LIMIT = 21\n\nfn double(n)\n  example double(2) is 4\n  return n * 2\nend double\n'


def output(code, mode="run"):
    with tempfile.TemporaryDirectory() as t:
        for name, body in (("lib.gnd", LIB), ("hours.csv", "name,hours,memo\n민수,8,\n지우,6,오후만\n"), ("a.gnd", code + "\n")):
            with open(os.path.join(t, name), "w", encoding="utf-8") as f:
                f.write(body)
        return ground(t, *mode.split(), "a.gnd")


names = [f"{i:02d}-{p[0]}.md" for i, p in enumerate(P, 1)]
short = [p[1].split(":")[0] for p in P]
for i, (slug, title, what, when, parts) in enumerate(P):
    o = [f"# {title}", "", what, "", "## 언제 쓰나", "", when, ""]
    if slug == "use":
        o += ["`lib.gnd`", "", "```", LIB.strip(), "```", ""]
    for heading, code, mode in parts:
        status, out = output(code, mode)
        plain = heading.endswith("다.")
        o += [heading if plain else f"## {heading}", "", "```", code, "```", "", "출력" if status == 0 else "출력 (문제를 알림)", "", "```", out, "```", ""]
    nav = ([f"[← 이전: {short[i - 1]}]({names[i - 1]})"] if i else []) + ["[목차](../README.md#문법-하나씩-보기)"]
    nav += [f"[다음: {short[i + 1]} →]({names[i + 1]})"] if i + 1 < len(P) else []
    FILES["grammar/" + names[i]] = "\n".join(o + ["---", "", " | ".join(nav), ""])

CORE = ("let-var", "text", "show", "if", "for", "fn", "as", "shape", "list", "map", "pick", "failure", "note", "guess")  # enough for most short programs


def table(core):
    return "\n".join(f"| {i} | [{p[1]}](grammar/{n}) | {p[2].split('. ')[0].rstrip('.')} |".replace("|>", "\\|>") for i, (p, n) in enumerate(zip(P, names), 1) if (p[0] in CORE) == core)

with open(os.path.join(ROOT, "tests", "README.template.md"), encoding="utf-8") as f:
    FILES["README.md"] = f.read().replace("@CORE@", table(True)).replace("@MORE@", table(False))

stale = []
for path, body in FILES.items():
    full = os.path.join(ROOT, path)
    try:
        with open(full, encoding="utf-8") as f:
            same = f.read() == body
    except OSError:
        same = False
    if not same:
        stale.append(path)
        if "--check" not in sys.argv:
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as f:
                f.write(body)
folder = os.path.join(ROOT, "grammar")
for name in os.listdir(folder):
    if "grammar/" + name not in FILES:
        stale.append("grammar/" + name)
        if "--check" not in sys.argv:
            os.remove(os.path.join(folder, name))
print("\n".join(stale) or "up to date")
sys.exit(1 if stale and "--check" in sys.argv else 0)
