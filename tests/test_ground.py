import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tests")]
import fuzz  # noqa: E402
from groundlang import builtin, format  # noqa: E402
from groundlang.syntax import KEYWORDS  # noqa: E402


def ground(*args, cwd=None, stdin=""):
    return subprocess.run([sys.executable, "-m", "groundlang", *args], cwd=cwd, env={**os.environ, "PYTHONPATH": ROOT, "PYTHONIOENCODING": "utf-8"}, input=stdin, capture_output=True, text=True, encoding="utf-8")


class Language(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_short_ways_give_the_same(self):
        """What the compiler writes in a shorter form must do what the reference interpreter does."""
        for body in ("match(s, '(\\d+)(z)?').groups[0] ?? \"no\"", "match(s, '(\\d+)(z)?').groups[1] ?? \"no\"", "match(s, '(\\d+)').groups[1] ?? \"no\"", "match(s, 'x \\d+').text.upper() ?? \"no\"",
                     "trim(match(s, '(x )|y').groups[0]) ?? \"no\"", "match(s, 'x').groups[0] ?? \"no\"", "text(s)", "match_replace(s, '\\d', \"#\")", "if s matches 'x' then match(s, 'x').at else -1"):
            for kind in (": text", ""):
                for arg in ('"x 12"', '"-"', '""', '"yz 3z"') + (() if kind else ("3", "none", "[1]")):
                    src = f"let s_ = {arg}\nfn f(s{kind}) effect\n  return [{body}, {body}]\nend f\nlet s = f(s_)\nshow s\n"
                    got = fuzz.outcome(src, False)
                    self.assertNotEqual(got[0], "static", got)
                    self.assertEqual(got, fuzz.outcome(src, True), src)

    def test_doubts(self):
        """Ground speaks up by itself when data does something that the program did not say it expected."""
        head = 'let t = {a: 5, b: 9} as {a: number 0.., b: number 0..}\n'
        for code, notes in ((head + "show t.a - t.b", 1), (head + "show t.b - t.a", 0), (head + "let d: number = t.a - t.b\nshow d", 0), (head + "show abs(t.a - t.b)", 0), (head + "show t.a - t.b < 0", 0),
                            (head + "let ts = [t] as [{a: number 0.., b: number 0..}]\nshow map(ts, x -> x.a - x.b)", 1), (head + "show t.a - 9", 0), ("let t = {a: 5, b: 9} as {a: number, b: number}\nshow t.a - t.b", 0),
                            ('show (seconds("09:00") - seconds("10:00")) // 60', 1), ("fn f(a: int 0.., b: int 0..)\n  example f(2, 1) is 1\n  return a - b\nend f\nshow f(1, 2)", 1),
                            ("fn f(a: int 0.., b: int 0..) -> number\n  example f(2, 1) is 1\n  return a - b\nend f\nshow f(1, 2)", 0),
                            ('show len(lines(read("no.txt")))', 1), ('show len(lines(read("no.txt")) ?? [])', 0), ('show len(lines(read("p.gnd")))', 0)):
            with open(os.path.join(self.tmp.name, "no.txt"), "w"):
                pass
            for _ in range(2):  # translated, then stored
                r = self.go(code)
                self.assertEqual((r.returncode, r.stderr.count("note:")), (0, notes), code + r.stderr)
                self.assertNotIn("note:", r.stdout)

    def test_text_with_a_form(self):
        self.assertEqual(self.out("let xs = [\"a@b\", \"c@d\"] as [text '\\S+@\\S+']\nshow len(xs)"), "2\n")
        self.fails("show [\"a@b\", \"error 5\"] as [text '\\S+@\\S+']", "item 2 must be text '\\S+@\\S+', got \"error 5\"")
        self.assertEqual(self.out("show {a: \"x1\"} as {a: text 'x\\d'?}\nshow [\"q\"] as [text 'x'] ?? \"no\""), '{"a": "x1"}\nno\n')

    def test_where_behind_a_let(self):
        self.assertEqual(self.out("let m = {a: 40, b: 60} as {*: number 0..100} where sum(values(m)) == 100\nshow keys(m)"), "a\nb\n")
        self.fails("let m = {a: 40, b: 90} as {*: number 0..100} where sum(values(m)) == 100\nshow keys(m)", "p.gnd:1", "`m` breaks what stands after `where`")
        self.fails("fn f(x) effect\n  if x > 0\n    let y = x where y < 5\n    show y\n  end if\nend f\nf(3)\nf(7)", "p.gnd:3")

    def test_maps_made_by_a_loop(self):
        self.assertEqual(self.out('let ws = ["a", "b", "a"]\nshow {w: len(w) for w in ws}\nshow {w + "!": {n: 1} for w in ws if w != "b"}\nlet rows = [{k: "x", v: 3}]\nshow {r.k: r.v for r in rows}\nshow {for_: 1, b: [x for x in ws]}'),
                         '{"a": 1, "b": 1}\n{"a!": {"n": 1}}\n{"x": 3}\n{"for_": 1, "b": ["a", "b", "a"]}\n')
        self.fails("show {[1]: 2 for x in [1]}", "the key must be")
        self.fails("show {x for x in [1]}", "unique(list)", code=2)

    def test_sharing_work(self):
        """Several processors must give what one gives: values, failures, notes, and nothing when it is not certain."""
        head = """let known = [[1], [2]]
let sizes = {a: 2, b: 5} as {a: number 0.., b: number 0..}
fn slow(n)
  example slow(3) is 3
  var c = 0
  for i in range(0, 3000)
    c += i % 2
  end for
  return n + c - c
end slow
fn row(n)
  example row(1) is [1, {n: 1}]
  return [slow(n), {n: n}]
end row
fn same(n)
  example same(0) is [1]
  return known[slow(n) % 2]
end same
fn odd(n: int 0..)
  example odd(1) is 1
  return if slow(n) == 777 or n == 900 then number("no") else n
end odd
fn less(n: number 0..)
  example less(1) is 1
  return if slow(n) > 1000 then sizes.a - sizes.b else n
end less
fn add(xs, n)
  example add([1], 2) is 2
  push(xs, slow(n))
  return len(xs)
end add
fn at(n)
  example at(1) fails
  return [1, 2][slow(n) + 5]
end at
"""
        for code in ("show sum(range(0, 1200), i -> slow(i))", "show [slow(i) / 7 for i in range(0, 1200) if slow(i) % 3 == 0] |> len", "show count(range(0, 1200), i -> slow(i) > 7)",
                     "let rs = map(range(0, 900), i -> row(i))\nshow rs[800]", "show max_by(range(0, 900), i -> slow(i) % 500)", "show len(group_by(range(0, 900), i -> slow(i) % 5))", "show count_by(range(0, 900), i -> slow(i) % 5)",
                     "let ks = [same(i) for i in range(0, 900)]\npush(ks[0], 9)\nshow ks[898]\nshow known", "show [odd(i) for i in range(0, 1200)]", "show sum(range(0, 1200), i -> less(i))",
                     "let g = [0]\nshow [add(g, i) for i in range(0, 900)] |> max\nshow len(g)", "show [at(i) for i in range(0, 900)] ?? \"none\"", "show {slow(i): i for i in range(0, 900)} |> len", "show [[slow(i + j) for j in range(0, 30)] for i in range(0, 30)][29]"):
            got = []
            for cores in ("1", "4"):
                with mock.patch.dict(os.environ, GROUND_CORES=cores):
                    r = self.go(head + code)
                got.append((r.returncode, r.stdout, r.stderr))
            self.assertEqual(*got, code)
            self.assertNotIn("type: ", got[0][2].replace("type: number", ""), code + got[0][2])

    def test_names_of_python_methods(self):
        self.assertEqual(self.out('let s = " x ab "\nshow "{s.strip().startswith("x")} {s.endswith("b")} [{s.strip()}]"\nshow filter(["x a", "b"], l -> not l.startswith("x ")) |> len'), "true false [x ab]\n1\n")
        self.fails('show "xax".strip("x")', "trim", code=2)

    def test_starting_through_a_link(self):
        if os.name == "nt":
            self.skipTest("bin/ground is for Linux and Mac")
        folder, file = os.path.join(self.tmp.name, "folder"), os.path.join(self.tmp.name, "file")
        os.symlink(os.path.join(ROOT, "bin"), folder)
        os.symlink(os.path.join(ROOT, "bin", "ground"), file)
        for start in (os.path.join(folder, "ground"), file, os.path.join(ROOT, "tests", "..", "bin", "ground")):
            self.assertEqual(subprocess.run([sys.executable, start, "-c", "show 1"], capture_output=True, text=True).stdout, "1\n")

    def test_same_name_outside_a_function(self):
        out = self.go("let n = 5\nlet rows = [1, 2]\nfn own(rows) effect\n  let n = len(rows)\n  return n\nend own\nfn outer() effect\n  return n\nend outer\nshow [own([7]), outer(), n, rows[1]]\n", verb=("run",))
        self.assertIn("1\n5\n5\n2", out.stdout + out.stderr)

    def go(self, src, *args, verb="run"):
        path = os.path.join(self.tmp.name, "p.gnd")
        with open(path, "w", encoding="utf-8") as f:
            f.write(src)
        return ground(*([verb] if isinstance(verb, str) else verb), path, *args, cwd=self.tmp.name)

    def out(self, src, *args):
        r = self.go(src, *args)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def fails(self, src, *needles, code=None):
        r = self.go(src)
        self.assertIn(r.returncode, [code] if code else [1, 2], r.stdout + r.stderr)
        for n in needles:
            self.assertIn(n, r.stderr)

    def test_values_and_control_flow(self):
        self.assertEqual(self.out('var n = 0\nfor i, x in ["a", "b"]\n  n = n + i\nend for\nwhile n < 5 upto 9\n  n = n + 1\nend while\nshow n'), "5\n")
        self.assertEqual(self.out('show [1, 2, 3]\n  |> filter(x -> x > 1)\n  |> map(x -> x * 2)\n  |> join(",")'), "4,6\n")
        self.assertEqual(self.out('show 2 + 3 * 4 - 1\nshow not 1 == 2 and "a" not in ["b"]'), "13\ntrue\n")
        self.assertEqual(self.out('show "in {1 + 1} \\{x\\} {} {"'), "in 2 {x} {} {\n")

    def test_lambda_captures_values(self):
        self.assertEqual(self.out("let fs = []\nfor i in range(3)\n  push(fs, x -> x + i)\nend for\nshow map(fs, f -> f(10))"), "10\n11\n12\n")

    def test_failures_are_loud_and_handled_only_on_purpose(self):
        self.fails("let m = {port: 1}\nshow m.prt", "no key 'prt'", "did you mean `port`")
        self.assertEqual(self.out('let m = {a: 1}\nshow m.b ?? 7\nlet r = try read("nope")\nshow r.ok'), "7\nfalse\n")
        self.fails('show ("a" == 1) ?? true', "comparing text with number")

    def test_no_truthiness_no_endless_loop_no_endless_recursion(self):
        self.fails("let xs = [1]\nif xs\nend if", "len(x) > 0")
        self.fails("while true upto 10\n  let x = 1\nend while", "limit of 10")
        self.fails("fn f(x)\n  example f(1) is 1\n  return f(x)\nend f\nshow f(1)", "calls itself")
        self.fails("fn f(x)\n  example f(1) is 1\n  return f(x)\nend f\nlet g = guess 1 because \"x\"\nshow f(g)", "calls itself")

    def test_static_check_reports_everything_and_runs_nothing(self):
        self.fails('show "ran"\nfn f(x)\n  let y = lenn(x)\n  y = 2\n  show y\n  return y\nend f\nf(1, 2)',
                   "no-example", "did you mean `len`", "constant", "is an effect", "takes 1 argument", "nothing was run", code=2)
        self.assertNotIn("ran\n", self.go('show "ran"\nshow nope').stdout)

    def test_wrong_end_label(self):
        self.fails("if true\n  let a = 1\nend for", "end if")

    def test_examples(self):
        r = self.go('fn f(x)\n  example f(1) is 2\n  example f("a") fails\n  return number(x) + 2\nend f', verb="test")
        self.assertEqual(r.returncode, 1)
        self.assertIn("got 3, expected 2", r.stdout)
        self.assertIn("1 example(s) passed, 1 failed", r.stdout)

    def test_weak_examples_are_found(self):
        weak = "fn big(n)\n  example big(50) is true\n  return n > 10\nend big"
        r = self.go(weak, verb=["test", "--strong"])
        self.assertEqual(r.returncode, 1)
        self.assertIn("`>` became `>=`", r.stdout)
        strong = weak.replace("  return", "  example big(10) is false\n  example big(11) is true\n  return")
        self.assertEqual(self.go(strong, verb=["test", "--strong"]).returncode, 0)

    def test_guess_follows_values(self):
        src = 'fn twice(x)\n  example twice(1) is 2\n  return x * 2\nend twice\nlet p = guess 10 because "unsure"\n'
        for use in ("show twice(p)", 'show "{p}"', "show [p]", "show len([p, 1])", "let m = {a: p}\nshow m.a", "show map([1], x -> x + p)",
                    'if p > 1\n  show "x"\nend if', "var z = 1\nif p > 1\n  z = 2\nend if\nshow z", "for i in range(p)\n  show i\nend for", 'show if p > 1 then 1 else 2'):
            self.assertIn("[guess 1]", self.out(src + use).split("\n\n")[0], use)
        self.assertNotIn("[guess", self.out(src + "show 5"))
        self.assertNotIn("[guess", self.out(src + 'show settle p by "conf says 10"'))
        self.fails(src + 'show settle p by ""', "evidence")
        self.assertEqual(self.go(src + "show p", verb=["run", "--strict"]).returncode, 3)

    def test_show_admits_what_it_cut(self):
        self.assertIn("997 of 1000 lines not shown", self.out("show range(1000) upto 3"))

    def test_use_shares_functions_and_constants(self):
        with open(os.path.join(self.tmp.name, "lib.gnd"), "w") as f:
            f.write("let K = 4\nfn k(x)\n  example k(1) is 5\n  return x + K\nend k")
        self.assertEqual(self.out('use "lib.gnd"\nshow k(1) + K'), "9\n")

    def test_python_bridge(self):
        self.assertEqual(self.out('show python("math.sqrt")(16)\nshow python("math.sqrt")(-1) ?? "bad"'), "4.0\nbad\n")

    def test_habits_from_other_languages(self):
        self.assertEqual(self.out('var n = 1\nn += 2\nn *= 5\nshow n\nshow " A ".trim().lower()\nshow [1, 2, 3, 4][1:3]\nshow "abc"[:2]\nshow [1, 2, 3][-1]'), "15\na\n2\n3\nab\n3\n")
        for wrong, right in (('print("x")', "`show x`"), ("let s = [1]\ns.append(2)", "`push(list, x)`"), ("def f(x)", "`fn name(...)`"),
                             ("fn f(x: str)\nend f", "`text`"), ("fn f(x)\n  example f(1) is 1\n  x + 1\nend f", "`return ...`")):
            self.fails(wrong, right, code=2)

    def test_more_habits(self):
        self.assertEqual(self.out("""let n = 5
show n > 3 ? "big" : "small"
let line = "ab12"
if match(line, 'x(\\d+)') == none
  show "no x"
end if
show match(line, '(\\d+)') != none
show int("7") + 1
show float("2.5") * 2
show str(3) + "a"
show int(3.7) ?? "not whole"
show none.n ?? 3 if false else 4
show !(n > 9) && n > 1 || false
show match(line, '(\\d+)').group(1) + match(line, '(\\d+)').groups[1] + match(line, '([a-z]+)').group()
show match(line, '([a-z]+)(\\d+)').groups()[1]
show [{book: "a", days: 3}] as [{book: text, days: int 0.. by book}]"""), "big\nno x\ntrue\n8\n5.0\n3a\nnot whole\n4\ntrue\n1212ab\n12\n{\"book\": \"a\", \"days\": 3}\n")

    def test_kinds_cut_values_out_of_text(self):
        source = """let kg = ["tom 4.5 kg", "ann 3 kg"] as [number 0..20 '\\S+ (\\S+) kg']
show sum(kg)
show ["about -3 kg", "7 kg"] as [number 'kg$']
let disks = lines("root used 41%\\ndata used 87%") as [{name: text, used: int 0..100} '(\\S+) used (\\d+)%' by name]
show max_by(disks, d -> d.used).name
show csv_parse("n,w\\na,3 kg\\nb,4 kg") as [{n: text, w: number '(.+) kg'}]
show [{w: "4.5 kg"}, {w: 3}] as [{w: number '(.+) kg'}]
show "3 lb" as number '(.+) kg' ?? "other"
"""
        for _ in range(2):  # the second run comes from the stored translation
            self.assertEqual(self.out(source), '7.5\n-3\n7\ndata\n{"n": "a", "w": 3}\n{"n": "b", "w": 4}\n{"w": 4.5}\n{"w": 3}\nother\n')
        self.fails("show [\"3.5 lb\"] as [number 0.. '(.+) kg']", "item 1 must be number 0.. '(.+) kg', got \"3.5 lb\"")
        self.fails("show [\"a used 410%\"] as [{n: text, used: int 0..100} '(.+) used (.+)%']", "`used` must be int 0..100, got 410")
        self.fails("show [\"x 3 kg\"] as [number '(\\d+) kg']", "has to cover the whole text")
        self.assertEqual(self.out("show [\"a 3 cm\"] as [{n: text, x: int '(.+) (.+) cm'}]"), '{"n": "a", "x": 3}\n')
        self.fails("show \"a\" as {n: text, x: int '(.)(.)(.)'}", "3 groups for 2 parts", code=2)
        self.fails("show {} as {*: number '(.)(.)'}", "2 groups", code=2)
        self.fails("show \"a\" as {n: text, m: text} '(.+)'", "1 groups for 2 parts", code=2)

    def test_examples_of_effect_functions(self):
        ok = """fn size_of(path) effect
  example size_of("a.txt") is 50 with {"a.txt": "50\\n"}
  example size_of("b.txt") is 25
  return number(read(path)) ?? 25
end size_of
fn report(path) effect
  example report("s.csv") shows "free: 2" with {"s.csv": "row,state\\n1,free\\n2,free\\n3,sold"}
  example report("s.csv") fails with {"s.csv": "row,state\\n1,fre"}
  show "free: {count(read_csv(path) as [{row: int, state: "free" | "sold"}], r -> r.state == "free")}"
end report
fn branch() effect
  example branch() is "main" with {"$ git branch": "main\\n"}
  example branch() fails with {"$ git branch": {code: 1, err: "no repository"}}
  return trim(run(["git", "branch"]).out)
end branch
fn save(path, n) effect
  example save("out/a.json", 3) is {n: 3}
  write(path, json_text({n: n}))
  return read_json(path)
end save
fn age(born: date) effect
  example age("2026-04-01") is 30 with {today: "2026-05-01", "$WHO": "ann"}
  require env("WHO") == "ann"
  return days_between(born, today())
end age
fn page(url) effect
  example page("https://example.com") is {a: 1} with {"https://example.com": {a: 1}}
  return json_parse(fetch(url))
end page
fn leave() effect
  example leave() fails
  exit(0)
end leave
"""
        for extra in ("", 'let g = guess 1 because "x"\nshow g\n'):  # both ways to run a program
            r = self.go(ok + extra, verb="test")
            self.assertIn("10 example(s) passed, 0 failed", r.stdout + r.stderr)
        for body, says in (("write(\"/tmp/ground-no\", \"x\")", "may only touch its own folder"), ("show read(\"/etc/hostname\")", "may only touch its own folder"), ("show today()", "does not say what `today()` is"),
                           ("show run([\"ls\"])", "does not say what `ls` prints"), ("show fetch(\"https://a.org\")", "does not say what is at `https://a.org`"), ("show 2", 'it showed "2", expected "1"')):
            r = self.go(verb="test", src=f"fn f() effect\n  example f() shows \"1\"\n  {body}\nend f")
            self.assertIn(says, r.stdout + r.stderr)
            self.assertEqual(r.returncode, 1)
        self.assertFalse(os.path.exists("/tmp/ground-no"))
        r = self.go('fn f() effect\n  example f() is 1 with {"../a": "x"}\n  return 1\nend f', verb="test")
        self.assertIn("not a file inside the folder", r.stdout + r.stderr)
        self.fails('fn f(x)\n  example f(1) is 1 with {"a": "x"}\n  return x\nend f\nshow f(1)', "`f` is pure", code=2)

    def test_failing_inputs_are_made_small(self):
        r = self.go("""fn window(a: int 0..100000, b: int 0..100000) -> int
  ensures result >= 0
  example window(700, 900) is 200
  return if a > 5000 then a - b else abs(a - b)
end window""", verb="test")
        self.assertIn("`window(5001, 5002)`", r.stdout + r.stderr)

    def test_together(self):
        self.assertEqual(self.out('show together([3, 1, 2], x -> x * 2)\nshow together([], x -> x) == []\nshow together([1, 0], x -> 1 // x) ?? "no"'), "6\n2\n4\ntrue\nno\n")
        self.assertEqual(self.out('let g = guess 2 because "x"\nshow sum(together([1, 2], x -> x * 1))\nshow g').split("\n")[0], "3")
        self.fails("show together([1, 0], x -> 1 // x)", "division by zero")
        self.fails("fn f(x)\n  example f(1) is 1\n  return together([x], y -> y)[0]\nend f", "`together` is an effect", code=2)

    def test_list_of_an_effect_function(self):
        self.assertEqual(self.out("""fn rows(xs) effect
  push(xs, 1)
  return [xs]
end rows
fn use(xs) effect
  let mine = rows(xs)
  mine[0][0] = 5
  return mine
end use
show use([2])[0]"""), "5\n1\n")

    def test_shared_lists_are_followed(self):
        """A program whose functions change each other's maps, with `none` in some places: no checks are left in it, and failures read the same."""
        source = """fn add(node, x: int) effect
  if node.left == none
    node.left = {value: x, left: none}
  else
    add(node.left, x)
  end if
end add
fn last(node)
  example last({value: 1, left: none}) is 1
  return node.value if node.left == none else last(node.left)
end last
let root = {value: 1, left: none}
for i in range(0, 5)
  add(root, i)
end for
show last(root)
"""
        self.assertEqual(self.out(source), "4\n")
        with open(os.path.join(self.tmp.name, "tree.gnd"), "w") as f:
            f.write(source)
        python = ground("python", os.path.join(self.tmp.name, "tree.gnd")).stdout
        self.assertNotIn("_index", python)
        self.assertNotIn("_check", python)
        self.fails(source + "show last(root.left.left.left.left.left.left)", "cannot look inside none")

    def test_python_forms_that_are_welcome(self):
        self.assertEqual(self.out("""let xs = [3, 1, 2]
show [x * 2 for x in xs if x > 1]
show [x for x in xs where x < 2]
show f"{len(xs)}" if True and not False else None
show [[y for y in range(x)] for x in [2]]
show max_by(["ann", "bob", "ann"], a -> count(["ann", "bob", "ann"], b -> a == b))"""), "6\n4\n1\n3\n[0, 1]\nann\n")
        self.fails("show [a for a, b in [1]]", "takes one name", code=2)
        self.fails('show max_by(["a", "b"], a -> 1)', "2 items share 1")
        self.fails('show days_between("2026-02-02", "2026-02-01")', "2026-02-01 is before 2026-02-02")
        for kind in ("[{a: int, b: int by a}]", "[{a: int, b: int} by a]"):
            twice = "show len(json_parse('[{\"a\": 3, \"b\": 2}, {\"a\": 3, \"b\": 9}]') as %s%s)"
            self.fails(twice % (kind, ""), "`a`")
        for place in ("[{a: int, b: int} where a <= b]", "[{a: int, b: int} by a where a <= b]", "[{a: int, b: int} by a] where a <= b"):
            self.fails("let r = json_parse('[{\"a\": 3, \"b\": 2}]') as " + place, "breaks the rule `a <= b`")

    def test_a_variable_may_have_any_name(self):
        """The tree of a program is made of tuples such as ("call", ...), and nothing may take a name for one."""
        for t in ("call", "set", "lit", "name", "list", "map", "lambda", "field", "index", "bin", "num"):
            self.assertEqual(self.out(f"var {t} = {{{t}: 2}}\nshow {t}.{t}\n{t} = 3\nfn f({t})\n  example f(1) is 1\n  return {t}\nend f\nshow f({t}: {t})\nshow [{t} for {t} in [4]]"), "2\n3\n4\n", t)

    def test_the_first_failure_stays_the_first(self):
        """compiler.ahead looks up `ys[u]` before the loop, but not when something else fails earlier."""
        src = "fn w(n: int, xs: [int], ys: [[int]], u: int)\n  example w(0, [], [], 0) is 0\n  var t = 0\n  for k in range(n)\n    t = t + %s\n  end for\n  return t\nend w\n"
        self.fails(src % "xs[u + 1] * ys[u][k]" + "show w(2, [1], [[1, 2]], 7)", "p.gnd:5", "index 8 is outside the list of length 1")
        self.fails(src % "ys[u][k] * xs[u + 1]" + "show w(2, [1], [[1, 2]], 7)", "p.gnd:5", "index 7 is outside the list of length 1")
        self.assertEqual(self.out(src % "ys[u][k] * xs[k]" + "show w(0, [1], [[1, 2]], 7)\nshow w(2, [3, 4], [[1, 2]], 0)"), "0\n11\n")

    def test_as_python(self):
        with open(os.path.join(self.tmp.name, "lib.gnd"), "w") as f:
            f.write("let K = 4")
        path = os.path.join(self.tmp.name, "p.gnd")
        with open(path, "w", encoding="utf-8") as f:
            f.write('use "lib.gnd"\nshow "안녕 {K} {args()}"\nshow run(["%s", "-c", "print(1)"]).out.trim()' % sys.executable.replace("\\", "\\\\"))
        self.assertIn("# show ", ground("python", path).stdout)
        out = os.path.join(self.tmp.name, "out.py")
        self.assertEqual(ground("python", path, out).returncode, 0)
        go = lambda *a: subprocess.run([sys.executable, "-I", "-X", "utf8", out, *a], capture_output=True, text=True, encoding="utf-8", cwd=self.tmp.name)
        self.assertEqual(go("x").returncode, 2)  # permission is asked for here too
        r = go("--allow-run", "x")
        self.assertEqual(r.stdout, '안녕 4 ["x"]\n1\n', r.stderr)
        with open(out, "w") as f:
            f.write("mine")
        self.assertEqual(ground("python", path, out).returncode, 2)

    def test_python_words_mean_what_they_mean_in_python(self):
        self.assertEqual(self.out('show find("hello", "l")\nshow "hello".find("z")\nshow max(3, 9, 4)\nshow min([2, 1])\nshow max([]) ?? "none"\nshow len(split(" a  b "))'), "2\n-1\n9\n1\nnone\n2\n")
        self.assertEqual(self.out("let m = match(\"ab12\", '([a-z])(\\d)')\nshow m.text\nshow m.groups[1]\nshow m.at\nshow len(match_all(\"a1b2\", '\\d'))\nshow match_replace(\"a1\", '\\d', \"\\\\1\")\nshow match(\"a\", '\\d') ?? \"no\""), "b1\n1\n1\n2\na\\1\nno\n")
        for wrong, right in (("show find(\"a1\", '\\d')", "`match(text"), ("show find('\\d+', \"a1\").text", "`match(text"), ("show sub('a', \"b\", \"a\")", "`match_replace("),
                             ("show find_all('a', \"a\")", "`match_all("), ("show match(\"a\", '(')", "bad regular expression")):
            self.fails(wrong, right, code=2)
        self.fails("show max(3)", "must be list, got number")
        self.fails('show max(1, "a")', "different kinds")

    def test_harmless_habits_are_accepted(self):
        src = 'example up("a") is "A"\nfn up(s):\n  return s.upper()\nend up\nexample up("b") is "C"\nfor i in [1]:\n  if i == 1 then\n    show up("x")\n  elif i == 2:\n    show 2\n  else:\n    show 3\n  end if\nend for'
        self.assertEqual(self.out(src), "X\n")
        self.assertIn("1 example(s) passed, 1 failed", self.go(src, verb="test").stdout)
        self.fails("example 1 is 1", "calls no function of this file", code=2)
        self.fails("show 1:", "expected end of line", code=2)

    def test_variables_may_be_called_like_built_ins(self):
        self.assertEqual(self.out('let lines = lines("b\\na")\nshow lines |> sort(text -> text)\nfn f(lines, map = 2)\n  example f(["a"], map: 3) is 4\n  return len(lines) + map\nend f\nshow f(lines)'), "a\nb\n4\n")

    def test_defaults_named_arguments_and_kinds(self):
        fn = "fn f(a: number, b: [text] = [], c: text? = none) -> text\n  example f(1) is \"1 0 none\"\n  push(b, \"x\")\n  return \"{a} {len(b) - 1} {c}\"\nend f\n"
        self.assertEqual(self.out(fn + 'show f(1)\nshow f(1)\nshow f(2, c: "z")'), "1 0 none\n1 0 none\n2 0 z\n")
        self.fails(fn + 'show f("a")', "`a` must be number, got text", code=2)
        self.fails(fn + "show f(1, [2])", "`b`, item 1 must be text, got number", code=1)
        self.fails(fn + "show f(1, d: 2)", "no parameter `d`", code=2)
        self.fails(fn + "show f()", "needs `a`", code=2)

    def test_mistakes_with_kinds_are_found_before_running(self):
        self.fails('show "ran"\nshow "1" + 2\nif "a"\nend if\nshow len(3)\nshow "a" matches \'(\'', "cannot compute text + number", "true or false, got text", "argument 1 must be text, list or map", "bad regular expression", code=2)

    def test_guess_reaches_files_and_later_lines(self):
        g = 'let p = guess 5 because "unsure"\n'
        self.assertIn("unsure", self.go(g + 'write("a.txt", "{p}")', verb=["run", "--allow-write=a.txt"]).stdout)
        r = self.go(g + 'write("b.txt", "{p}")', verb=["run", "--allow-all", "--strict"])
        self.assertEqual(r.returncode, 1)
        self.assertFalse(os.path.exists(os.path.join(self.tmp.name, "b.txt")))
        self.assertIn("1  [guess 1]", self.out(g + "var z = 1\nif p > 9\n  z = 2\nend if\nshow z"))
        self.assertIn("late  [guess 1]", self.out(g + 'fn f(x) effect\n  if x > 9\n    return 1\n  end if\n  show "late"\nend f\nf(p)'))
        self.assertIn("done\n", self.out(g + 'for i in [1, 2]\n  if p > 9\n    break\n  end if\nend for\nshow "done"'))

    def test_nothing_is_allowed_until_the_user_says_so(self):
        there = lambda name: os.path.exists(os.path.join(self.tmp.name, name))
        for src, what in (('write("a.txt", "x")', "writing `a.txt`"), ('run(["touch", "a.txt"])', "running `touch a.txt`"), ('show python("os.getcwd")()', "Python's `os.getcwd`"),
                          ('let w = write\nw("a.txt", "x")', "writing a file"), ('show ["a.txt"] |> map(p -> write(p, "x"))', "writing a file")):
            self.fails('show "ran"\n' + src, what, code=2)
        self.assertFalse(there("a.txt"))
        self.out('fn never() effect\n  write("a.txt", "x")\nend never\nshow python("math.sqrt")(4)')
        self.assertIn("before the file name", self.go('write("a.txt", "x")', "--allow-all").stderr + ground("run", os.path.join(self.tmp.name, "p.gnd"), "--allow-all").stderr)

    def test_permissions_hold_while_running(self):
        os.makedirs(os.path.join(self.tmp.name, "out"))
        os.symlink(self.tmp.name, os.path.join(self.tmp.name, "out", "up"))
        def go(option, src):
            return self.go(src, verb=["run", *option])
        write = 'let p = "{}"\nlet r = (try write(p, "x")) ?? none\nshow "went on"'
        for path in ("b.txt", "out/../b.txt", "out/up/b.txt", os.path.join(self.tmp.name, "b.txt"), "outer/b.txt"):
            for guess in ("", 'let g = guess 1 because "x"\n'):
                r = go(["--allow-write=out"], guess + write.format(path.replace("\\", "\\\\")))
                self.assertEqual((r.returncode, r.stdout), (1, ""), path)
                self.assertIn("permission", r.stderr)
        self.assertEqual(go(["--allow-write=out"], write.format("out/new/b.txt")).returncode, 0)
        self.assertEqual(go(["--allow-write=b.txt"], write.format("b.txt")).returncode, 0)
        self.assertEqual(go(["--allow-write="], "show 1").returncode, 2)
        cmd = 'let c = "{}"\nshow run_status([c, "{}"]).code'
        self.assertEqual(go(["--allow-run=echo hi"], cmd.format("echo", "hi")).stdout, "0\n")
        for option, a, b in (("echo hi", "echo", "no"), ("echo", "./echo", "hi"), ("echo", "echo2", "hi")):
            self.assertIn("permission", go([f"--allow-run={option}"], cmd.format(a, b)).stderr)
        py = 'let n = "{}"\nshow kind(python(n))'
        self.assertEqual(go(["--allow-python=json"], py.format("json.dumps")).stdout, "function\n")
        for name in ("json.codecs.open", "json.dumps.__globals__", "jsonx.y", "os.system", "math.__loader__"):
            self.assertIn("permission", go(["--allow-python=json"], py.format(name)).stderr, name)
        self.assertIn("permission", go(["--allow-read=out"], 'let p = "p.gnd"\nshow read(p)').stderr)
        self.assertEqual(go(["--allow-read=out"], 'show len(files("*.gnd"))').returncode, 2)

    def test_failed_commands_stop(self):
        go = lambda src: self.go(src, verb=["run", "--allow-run=sh"])
        r = go('let r = run(["sh", "-c", "echo 3; echo lost >&2; exit 1"])\nshow r.out')
        self.assertEqual((r.returncode, r.stdout), (1, ""))
        self.assertIn("ended with code 1: lost", r.stderr)
        self.assertEqual(go('show run_status(["sh", "-c", "exit 3"]).code\nlet r = try run(["sh", "-c", "exit 1"])\nshow r.ok\nshow trim(run(["sh", "-c", "echo hi"]).out)').stdout, "3\nfalse\nhi\n")
        self.fails('show run(["sh"]).code', "run_status", code=2)

    def test_ranges(self):
        self.assertEqual(self.out('let a: number 0..100 = 100\nlet b: number -5..-1 = -5\nlet c: number? ..3 = none\nlet d: [number 0..] = [0, 2.5]\nshow [a, b, c, d]'), "100\n-5\nnone\n[0, 2.5]\n")
        for spec, bad in (("number 0..100", "101"), ("number 0..", "-1"), ("number ..3", "3.5"), ("[number 1..2]", "[1, 3]")):
            self.fails(f"let v = {bad}\nlet a: {spec} = v", "must be " + spec.strip("[]"))
        self.fails("var n: number 0..2 = 1\nn += 1\nshow n\nn += 1\nshow n", "got 3")
        self.assertEqual(self.out("fn f(p: number 0..1)\n  example f(1) is 1\n  example f(2) fails\n  return p\nend f\nshow f(7) ?? 0"), "0\n")
        self.fails("let a: number 5..1 = 2", "is empty", code=2)
        self.fails('let a: number = "x"', "must be number, got text", code=2)

    def test_promises(self):
        good = "fn half(n: number 0..100) -> number\n  ensures result <= n\n  example half(4) is 2\n  return n / 2\nend half"
        r = self.go(good, verb="test")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("every one of 101 whole-number inputs", r.stdout)
        r = self.go(good.replace("0..100", ""), verb="test")
        self.assertEqual(r.returncode, 1)
        self.assertRegex(r.stdout, r"half\(-\S+\)`: this promise does not hold")
        self.fails(good.replace("0..100", "") + "\nshow half(-4)", "p.gnd:2: ensures")
        r = self.go('fn head(xs: [text]) -> text\n  ensures result in xs\n  example head(["a"]) is "a"\n  require len(xs) > 0\n  let result = xs[0]\n  return result\nend head', verb="test")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("tested, not proved", r.stdout)
        self.fails("fn f(x)\n  ensures nope > 1\n  example f(1) is 1\n  return x\nend f", "`nope` is not defined", code=2)
        self.fails("ensures 1 == 1", "belongs inside a function", code=2)

    def test_quotes_inside_braces(self):
        self.assertEqual(self.out('let m = {a: "x"}\nlet k = "a"\nshow "{m[\\"{k}\\"]} {m["a"]} {m.b ?? \\"none\\"}"\nshow m.b ?? guess 3 because "x"').split("\n")[:2], ["x x none", "3  [guess 1]"])

    def test_as_and_shapes(self):
        head = 'shape Row = {name: text, hours: number 0..80, day: date?, team: "red" | "blue"}\n'
        csv = 'let rows = csv_parse("name,hours,day,team\\nann,{},{},{}\\n") as [Row]\nshow rows[0].hours + 1\nshow rows[0].day'
        self.assertEqual(self.out(head + csv.format("7.5", "", "red")), "8.5\nnone\n")
        for cells, said in ((("81", "", "red"), "item 1, `hours` must be number 0..80, got 81"), (("x", "", "red"), 'got "x"'), (("7", "2026-02-30", "red"), "must be date?"), (("7", "", "green"), '"red" | "blue", got "green"')):
            self.fails(head + csv.format(*cells), said)
            self.assertEqual(self.out(head + csv.format(*cells).replace("let rows = ", "show (").replace("[Row]\n", '[Row]) ?? "bad"\n').split("\n")[0]), "bad\n")
        for wrong in ("show rows[0].huors", "show map(rows, r -> r.huors)", "for r in rows\n  show r.huors\nend for", "show only(rows).huors", "show filter(rows, r -> r.huors > 1)"):
            self.fails(head + "let rows = [] as [Row]\n" + wrong, "did you mean `hours`?", code=2)
        self.assertEqual(self.out(head + 'var r = {name: "a", hours: 1, team: "red"} as Row\nr.extra = 2\nshow r.extra'), "2\n")
        self.fails(head + "let r = {} as Row\nshow r.name * 2", "cannot compute text * number", code=2)
        self.fails('show {nam: "a"} as {name: text}', "did you mean `nam`?")
        self.fails("let a = 1 as Nope", "there is no shape `Nope`", code=2)
        self.fails("shape A = A\nlet a = 1 as A", "only refers to itself", code=2)
        self.assertEqual(self.out('shape Tree = {name: text, kids: [Tree]}\nlet t = {name: "a", kids: [{name: "b", kids: []}]} as Tree\nshow t.kids[0].name'), "b\n")
        self.fails('shape Tree = {name: text, kids: [Tree]}\nlet t = {name: "a", kids: [{name: 1}]} as Tree', "has no `kids`")
        self.assertEqual(self.out('show [" 1 ", 2.0] as [int]\nshow "TRUE" as bool\nshow 5 as text\nshow "09:30" as time\nlet n = 1 + ("2" as int)\nshow n\nshow (try "x" as int).ok\nshow 1.5e3'), "1\n2\ntrue\n5\n09:30\n3\nfalse\n1500.0\n")
        for bad in ('"2.5" as int', '"1_0" as int', '"nan" as number', 'true as number', '"24:00" as time', '"2026-1-1" as date', "none as text", '[1] as text'):
            self.fails(f"show {bad}", "the value must be")
        with open(os.path.join(self.tmp.name, "lib.gnd"), "w") as f:
            f.write("shape Row = {n: int}\nlet unused_constant = 1")
        self.assertEqual(self.out('use "lib.gnd"\nshow ({n: "3"} as Row).n'), "3\n")
        r = self.go("shape P = {n: number 0..5, on: bool}\nfn f(p: P) -> number\n  ensures result != 3\n  example f({n: 1, on: true}) is 1\n  return p.n\nend f", verb="test")
        self.assertIn('"n": 3', r.stdout)

    def test_words_that_are_names_inside_a_line(self):
        self.assertEqual(self.out('fn span(start: number, end: number)\n  example span(1, end: 3) is 2\n  return end - start\nend span\nvar end = 5\nend += 1\nend = end + 1\nlet use = "x"\nshow "{end} {use}"\nfor other in [1]\n  show other\nend for\nshow map([1], end -> end + 1)\nshow span(1, 2)'), "7 x\n1\n2\n1\n")

    def test_no_twins_and_rules_inside(self):
        head = 'shape Row = {item: text, n: int where n > 0, m: int?}\n'
        for guess in ("", 'let g = guess 1 because "x"\n'):
            self.fails(head + guess + 'show [{item: "a", n: 1}, {item: "a", n: 2}] as [Row by item]', 'item 1 and item 2 have the same `item`: "a"')
            self.fails(head + guess + 'show [{item: "a", n: 0}] as [Row]', "item 1 breaks the rule `n > 0` of Row")
        self.assertEqual(self.out(head + 'let r: [Row by item] = [{item: "a", n: 1}, {item: "b", n: 1}]\nshow len(r)\nshow all([true, 1 < 2])\nshow any([false])\nshow all([1], x -> x > 0)'), "2\ntrue\nfalse\ntrue\n")
        self.fails(head + 'show [] as [Row by itm]', "did you mean `item`?", code=2)
        self.fails('show [] as [text by itm]', "have no part", code=2)

    def test_upto_needs_a_number(self):
        self.fails('show 1 upto "x"', "`upto` needs a number", code=2)
        for guess in ("", 'let g = guess 1 because "x"\n'):
            self.fails(guess + 'let m = {a: "x"}\nshow 1 upto m.a', "`upto` needs a number")
            self.fails(guess + 'let m = {a: "x"}\nwhile true upto m.a\n  show 1\nend while', "`upto` needs a number")

    def test_where(self):
        head = "shape Trip = {start: date, end: date, len: int 1..?} where start <= end and (len == none or len < 9)\n"
        ok = '{start: "2026-05-01", end: "2026-05-02"}'
        for guess in ("", 'let g = guess 1 because "x"\n'):
            self.assertEqual(self.out(head + guess + f"show ({ok} as Trip).end").split("\n")[0], "2026-05-02")
            self.fails(head + guess + 'show [{start: "2026-05-03", end: "2026-05-02"}] as [Trip]', "item 1 breaks the rule `start <= end and (len == none or len < 9)` of Trip")
        self.fails(head + 'fn f(t: Trip)\n  example f(' + ok + ') is 1\n  return 1\nend f\nlet t = {start: "2026-05-03", end: "2026-05-02"}\nshow f(t)', "`t` breaks the rule")
        self.assertEqual(self.out(head + 'show ({start: "2026-05-03", end: "2026-05-02"} as Trip) ?? "bad"'), "bad\n")
        self.fails("shape A = {n: int} where m > 1", "`m` is not defined", code=2)
        self.fails("let k = 1\nshape A = {n: int} where n > k", "`k` is not defined", code=2)
        self.fails('shape A = {n: int} where n > number(env("X"))', "cannot use `env`", code=2)
        self.fails("shape A = {n: int} where n", "must be true or false", code=2)
        self.fails("shape A = int where n > 1", "compares the parts of a map", code=2)
        self.fails("shape A = {n: int, t: text} where n > t", "cannot order number and text", code=2)
        r = self.go("shape P = {a: int 0..50, b: int 0..50} where a <= b\nfn f(p: P) -> number\n  ensures result >= 0\n  example f({a: 1, b: 2}) is 1\n  return p.b - p.a\nend f", verb="test")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("kept its promises", r.stdout)
        self.assertEqual(self.out('show seconds("01:01")\nshow (try number("1e999")).ok'), "3660\nfalse\n")

    def test_picking_and_tables(self):
        self.assertEqual(self.out('let xs = [{k: "a", n: 1}, {k: "b", n: 2}, {k: "a", n: 0}]\nshow only(filter(xs, x -> x.n == 2)).k\nshow max_by(xs, x -> x.n).k\nshow min_by(xs, x -> x.n).n\nshow count_by(xs, x -> x.k)\nshow len(group_by(xs, x -> x.k).a)\nshow key_by(xs, x -> x.n)[2].k'), 'b\nb\n0\n{"a": 2, "b": 1}\n2\nb\n')
        for bad, said in (("only([1, 1])", "expected one item, got 2"), ("only([])", "empty"), ("max_by([1, 2], x -> 0)", "2 items share"), ("key_by([1, 1], x -> x)", "two items"), ('csv_parse("")', "no header"), ('csv_parse("a,a\\n1,2")', "two columns"),
                          ('csv_parse("a,b\\n1")', "line 2 has 1 cells"), ("json_parse('{\"a\": 1, \"a\": 2}')", "twice"), ("json_parse('[NaN]')", "not a number"), ('add_days("2026-02-30", 1)', "not a date")):
            self.fails(f"show {bad}", said)
            self.assertEqual(self.out(f'show {bad} ?? "x"'), "x\n")
        rows = '[{a: "x, \\"y\\"", b: 1}, {a: "two\\nlines", b: none}]'
        self.assertEqual(self.out('let r = ' + rows + '\nlet back = csv_parse(csv_text(r))\nshow back[0].a == r[0].a and back[1].a == r[1].a and back[1].b == ""'), "true\n")
        self.assertEqual(self.out('show add_days("2024-02-28", 2)\nshow days_between("2026-12-25", "2027-01-01")\nshow weekday("2026-12-25")\nshow len(today())'), "2024-03-01\n7\nfriday\n10\n")

    def test_fetch(self):
        import http.server
        import threading

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response({"/ok": 200, "/away": 302}.get(self.path, 404))
                self.send_header("location", "http://localhost:%d/ok" % self.server.server_port)
                self.end_headers()
                self.wfile.write("안녕".encode())

            def do_POST(self):
                body = self.rfile.read(int(self.headers["content-length"]))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *a):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        at = f"http://127.0.0.1:{server.server_port}"
        old = {k: os.environ.pop(k, None) for k in ("http_proxy", "HTTP_PROXY")}
        self.addCleanup(lambda: os.environ.update({k: v for k, v in old.items() if v}))
        go = lambda src, *allow: self.go(src, verb=["run", *allow])
        self.assertEqual(go(f'show fetch("{at}/ok")', "--allow-net=127.0.0.1").stdout, "안녕\n")
        self.assertEqual(go(f'show fetch("{at}/ok", {{method: "POST", body: {{a: 1}}}})', "--allow-net=127.0.0.1").stdout, '{"a": 1}\n')
        self.assertEqual(go(f'show fetch("{at}/no") ?? "none"', "--allow-net=127.0.0.1").stdout, "none\n")
        self.assertIn("permission", go(f'show fetch("{at}/away") ?? "none"', "--allow-net=127.0.0.1").stderr)
        self.assertEqual(go(f'show fetch("{at}/ok")').returncode, 2)
        for option in ("--allow-net=example.com", "--allow-net=127.0.0.1:1", "--allow-net=*.0.0.1"):
            r = go(f'let u = "{at}/ok"\nshow fetch(u) ?? "none"', option)
            self.assertEqual((r.returncode, r.stdout), (0, "안녕\n") if option.endswith("*.0.0.1") else (1, ""), option)
        for trick in (f"http://127.0.0.1@localhost:{server.server_port}/ok", f"http://localhost:{server.server_port}@127.0.0.1/ok", "http://127.0.0.1 .x/ok", "//127.0.0.1/ok"):
            self.assertIn("not a web address", go(f'let u = "{trick}"\nshow fetch(u) ?? "none"', "--allow-net=127.0.0.1").stderr, trick)
        self.assertIn("not a web address", go('let u = "file:///etc/passwd"\nshow fetch(u) ?? "none"', "--allow-net").stderr)

    def test_needs(self):
        r = json.loads(self.go('fn save(p) effect\n  write(p, "x")\nend save\nsave("a")\nshow run(["git", "log"]).out\nshow read("b")\nlet p = guess 80 because "x"\nshow p', verb=["needs", "--json"]).stdout)
        self.assertEqual([(n["kind"], n["what"]) for n in r["needs"]], [("write", "decided while running"), ("run", "git log"), ("read", "b"), ("guess", "80")])
        self.assertEqual(r["options"], ["--allow-write=FOLDER", "--allow-run=git"])

    def test_command_line(self):
        self.assertEqual(ground("-c", "show 1 + 1").stdout, "2\n")
        self.assertEqual(json.loads(self.go("show x", verb=["check", "--json"]).stdout)[0]["code"], "undefined")
        self.assertIn("Ground", ground().stdout)
        self.assertEqual(ground("run", "nope.gnd").returncode, 2)
        self.assertEqual(ground("bogus").returncode, 2)
        r = ground("repl", stdin="let a = 3\na + 1\nfn f(x)\n  example f(1) is 2\n  return x + 1\nend f\nf(a)\nshow zz\n1 / 0\na\n")
        for part in ("> 4", "`zz` is not defined", "division by zero", "> 3"):
            self.assertIn(part, r.stdout)

    def test_lessons(self):
        from groundlang.lessons import LESSONS
        for lang, right in (("ko_KR.UTF-8", "맞았습니다!"), ("C", "Right!")):
            answers = "\n".join(a for _, _, a, _ in LESSONS)
            r = subprocess.run([sys.executable, "-m", "groundlang", "learn"], input='show "wrong"\n' + answers + "\n", capture_output=True, text=True, encoding="utf-8",
                               env={**os.environ, "PYTHONPATH": ROOT, "PYTHONIOENCODING": "utf-8", "LC_ALL": lang, "LANG": lang})
            self.assertEqual(r.stdout.count(right), len(LESSONS), r.stdout + r.stderr)

    def test_fmt(self):
        messy = 'fn f(x)\nexample f(1) is [\n1,\n2\n]\nif x > 1   # note\nreturn [3]\nelse\nreturn [x, 2]\nend if\nend f\n\n\n\nshow f(1)\n|> len()\nshow "a\n   b"'
        neat = format.tidy(messy)
        self.assertEqual(neat, 'fn f(x)\n  example f(1) is [\n    1,\n    2\n  ]\n  if x > 1   # note\n    return [3]\n  else\n    return [x, 2]\n  end if\nend f\n\nshow f(1)\n  |> len()\nshow "a\n   b"\n')
        self.assertEqual(format.tidy(neat), neat)

    def test_both_engines_agree_and_no_guess_leaks(self):
        out, sys.stdout = sys.stdout, io.StringIO()
        try:
            self.assertEqual(fuzz.main(400, 50000), 0, sys.stdout.getvalue()[-3000:])
            self.assertEqual(fuzz.main(400, 50000, fuzz.Knowing), 0, sys.stdout.getvalue()[-3000:])
            for make in (fuzz.Loops, fuzz.Grids, fuzz.Walks, fuzz.Shared):
                self.assertEqual(fuzz.main(120, 50000, make), 0, sys.stdout.getvalue()[-3000:])
            self.assertEqual(fuzz.facts(240, 50000), 0, sys.stdout.getvalue()[-3000:])
            self.assertEqual(fuzz.speed(400, 50000), 0, sys.stdout.getvalue()[-3000:])
            self.assertEqual(fuzz.leaks(400, 50000), 0, sys.stdout.getvalue()[-3000:])
        finally:
            sys.stdout = out

    def test_guide_and_readme_match_the_language(self):
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
            readme = f.read()
        guide = ground("guide", "all").stdout
        for name in [n for n in (*builtin.PURE, *builtin.EFFECT) if "\u00b7" not in n]:
            self.assertRegex(readme, rf"\b{name}\b")
            self.assertRegex(guide, rf"\b{name}\b")
        for word in KEYWORDS - {"true", "false"}:
            self.assertRegex(readme, rf"`[^`]*\b{word}\b")
        with open(os.path.join(self.tmp.name, "lib.gnd"), "w") as f:
            f.write("let unused_constant = 1")
        block = guide.split("```")[3]
        self.assertEqual(self.go(block).returncode, 0, self.go(block).stderr)
        self.assertEqual(self.go(block, verb="test").returncode, 0)

    def test_the_stored_form_is_only_used_while_it_is_true(self):
        lib, main = os.path.join(self.tmp.name, "lib.gnd"), os.path.join(self.tmp.name, "p.gnd")
        env = {**os.environ, "PYTHONPATH": ROOT, "XDG_CACHE_HOME": self.tmp.name, "LOCALAPPDATA": self.tmp.name, "PYTHONIOENCODING": "utf-8"}
        room = os.path.join(self.tmp.name, "ground")

        def go(*options, **more):
            return subprocess.run([sys.executable, "-m", "groundlang", "run", *options, main, "7"], env={**env, **more}, cwd=self.tmp.name, capture_output=True, text=True, encoding="utf-8")

        def save(path, src):
            with open(path, "w", encoding="utf-8") as f:
                f.write(src)
        save(lib, "fn twice(x)\n  example twice(2) is 4\n  return x * 2\nend twice\n")
        save(main, 'use "lib.gnd"\nshape Row = {n: int 0..9, m: int?} where n != 5\nlet n = args()[0] as int\nshow twice(n)\nwrite("out.txt", "x")\nlet r = [{n: n}] as [Row by n]\nshow r[n - 7].n\nshow r[n]')
        refused = go()
        self.assertEqual((refused.returncode, os.path.exists(room) and os.listdir(room) or []), (2, []))
        first, second = go("--allow-write=."), go("--allow-write=.")
        self.assertEqual(len(os.listdir(room)), 1)
        self.assertEqual((first.returncode, first.stdout, first.stderr), (second.returncode, second.stdout, second.stderr))
        self.assertEqual((second.returncode, second.stdout), (1, "14\n7\n"))
        self.assertIn("p.gnd:8: failure: index 7 is outside the list of length 1", second.stderr)
        self.assertEqual((go().returncode, go().stderr), (2, refused.stderr))  # permission is asked for every time
        self.assertEqual(go("--allow-write=other").returncode, 2)
        save(lib, "fn twice(x)\n  example twice(2) is 5\n  return x * 2 + 1\nend twice\n")
        self.assertIn("15\n", go("--allow-write=.").stdout)
        os.unlink(lib)
        self.assertIn("does not exist", go("--allow-write=.").stderr)
        with open(os.path.join(room, os.listdir(room)[0]), "wb") as f:
            f.write(b"broken")
        save(main, "show 1")
        self.assertEqual(go().stdout, "1\n")
        os.unlink(os.path.join(room, os.listdir(room)[0]))
        self.assertEqual((go(GROUND_CACHE="off").stdout, os.listdir(room)), ("1\n", []))
        if os.name != "nt":
            os.chmod(room, 0o777)  # others could put something there
            self.assertEqual((go().stdout, os.listdir(room)), ("1\n", []))
        save(main, 'show guess 1 because "x"')
        self.assertIn("[guess 1]", go().stdout)

    def test_left_out_tests_change_no_message(self):
        both = lambda src: [(r.returncode, r.stdout, r.stderr.split("    values here")[0]) for r in (self.go(src), self.go(src, verb=["run", "--reference"]))]
        for src, needle in {
            "let xs = [1, 2]\nfor i in range(3)\n  show xs[i]\nend for": "index 2 is outside the list of length 2",
            "let xs = [1, 2]\nlet i = 5\nxs[i] = 1": "index 5",
            "let xs = [[1], [2]]\nlet i = 1\nshow xs[i][i]": "index 1 is outside the list of length 1",
            "fn at(xs: [int], i)\n  example at([1], 0) is 1\n  return xs[i]\nend at\nshow at([1], 4) ?? 9\nshow (try at([1], 4)).reason\nshow at([1], 4)": "index 4",
            "var n = 0\nwhile n < 5 upto 3\n  n += 1\nend while": "limit of 3",
            "var n = 0\nwhile n < 3 upto 3\n  n += 1\nend while\nshow n\nshow 1 / (n - 3)": "division by zero",
            'let m = {}\nfor w in split("a b a")\n  m[w] = (m[w] ?? 0) + 1\nend for\nshow m\nlet k = "z"\nshow m[k]': "no key 'z'",
            "let xs = []\nlet ys = xs\npush(ys, \"a\")\nshow xs[0] + 1": "cannot compute text + number",
            'fn put(xs)\n  example put([1]) is 2\n  push(xs, "b")\n  return len(xs)\nend put\nlet xs = [1]\nshow put(xs)\nshow xs[1] * 2': "cannot compute text * number",
            'fn add(xs) effect\n  push(xs, "b")\n  return len(xs)\nend add\nlet xs = [1]\nshow add(xs)\nshow xs[1] * 2': "cannot compute text * number",
            "fn f(a, b)\n  example f(1, 1) is 2\n  return a + b\nend f\nlet g = f\nshow f(1, 2)\nshow g(1, 2)\nshow g(1, \"a\")": "cannot compute number + text",
            'shape R = {a: int, ok: bool} where ok\nshow json_parse(\'[{"a": 1, "ok": true}, {"a": 1, "ok": false}]\') as [R]': "breaks the rule",
            'show json_parse(\'[{"a": 1, "a": 2}]\') as [{a: int}]': "there twice",
            'show json_parse(\'[{"a" : 1, "a" :2, "b":":"}]\') as [{a: int, b: text}]': "there twice",
            'show csv_parse("a,b\\n1,2\\n1,3") as [{a: int} by a]': "have the same `a`",
        }.items():
            a, b = both(src)
            self.assertEqual(a, b, src)
            self.assertIn(needle, a[2], src)

    def test_where_in_place(self):
        trip = """let t = json_parse('{"a": "%s", "return": "2026-05-08"}') as {a: date, return: date} where a <= return\nshow days_between(t.a, t.return)"""
        self.assertEqual(self.out(trip % "2026-05-01"), "7\n")
        self.fails(trip % "2026-05-09", "breaks the rule `a <= return`")
        self.assertEqual(self.out("""show json_parse('{"a": 5, "b": 2}') as {a: int, b: int} where a < b ?? "no\""""), "no\n")
        self.fails("""show json_parse('[{"n": 3, "m": 2}]') as [{n: int, m: int} where n < m by n]""", "breaks the rule `n < m` of")
        self.fails("shape A = [int] where 1 < 2", "`where` needs items whose parts are written here")

    def test_sum_and_count_by_a_function_and_maps_with_any_keys(self):
        self.assertEqual(self.out('let xs = [{n: 1}, {n: 5}]\nshow sum(xs, x -> x.n)\nshow count(xs, x -> x.n > 2)\nlet count = 3\nshow count'), "6\n1\n3\n")
        share = """let s = json_parse('{"a": %s, "b": "20"}') as {*: number 0..100}\nshow sum(values(s))"""
        self.assertEqual(self.out(share % 5), "25\n")
        self.fails(share % 500, "`a` must be number 0..100, got 500")
        self.fails("fn f(m: {*: int})\n  example f({a: 1}) is 1\n  return m.a\nend f\nshow f(json_parse('{\"a\": 1.5}'))", "`a` must be int")
        self.fails('show sum(["a"])', "sum: every value must be a number, got text")
        self.fails('show sum([1], x -> "a")', "sum: every value must be a number, got text")
        self.fails("show {a: 1} as {*: int 0..", "to close the kind of a map")

    def test_an_exit_code_nobody_looks_at(self):
        self.fails('let r = run_status(["git"])\nshow r.out', "p.gnd:1: unread", "use `run`", code=2)
        ok = 'fn ask() effect\n  return run_status(["git"])\nend ask\nfn why() effect\n  let r = run_status(["git"])\n  show r["code"]\nend why\nshow 1'
        self.assertEqual(self.go(ok, verb="check").returncode, 0)

    def test_lists_made_from_lists(self):
        self.assertEqual(self.out('let m = {a: [3, 1]}\nlet k = "a"\nshow map(filter(map(m[k], x -> x + 1), x -> x > 2), x -> [x, x])\nshow sum(map(m[k], x -> len(map(m[k], y -> y))))'), "[4, 4]\n4\n")

    def test_by_may_be_a_name(self):
        self.assertEqual(self.out('let by = [1]\nfor x in by\n  show "{by} {x}"\nend for\nlet p = settle (guess 3 because "x") by "conf"\nshow p'), "[1] 1\n3\n")

    def test_grammar_pages_are_up_to_date(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tests", "build_docs.py"), "--check"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class Blood(unittest.TestCase):
    """The translation to machine code, see native.py. tests/blood.py compares many more programs."""
    CODE = """fn work(n: int, xs: [int]) -> [number]
  example work(1, [1]) is [1]
  let out = []
  for i, x in xs
    var t = 0
    while t * t < x + i * n upto 1000
      t += 1
    end while
    if t % 2 == 1 or len(out) == 0
      push(out, t)
    end if
  end for
  return out + filter(xs, x -> x // -3 < -2)
end work
fn big(n: int)
  example big(1) is 3
  var out = 1
  for i in range(n)
    out *= 3
  end for
  return out
end big
show work(7, [1, 20, 300, -4])
show big(30) + big(60)
let row = [4, 5]
for i in range(3)
  row[i] = i
end for
"""

    def both(self, tool, room):
        from groundlang import cli, compiler, native
        out = []
        for make in (compiler.Compiler, native.Native):
            c, said = make(cli.prepare("x", self.CODE)), io.StringIO()
            parts = make is native.Native and c.parted(tool, room)
            c.load()
            if parts:
                if os.path.basename(tool) != "none":
                    self.assertEqual(parts.build(wait=True), 0)
                parts.place(c.space)
                self.assertEqual(parts.ready, os.path.basename(tool) != "none")
                self.assertGreaterEqual(len(parts.pieces), 3)
            with contextlib.redirect_stdout(said):
                try:
                    c.run()
                except Exception as e:
                    said.write(c.explain(e).message)
            out.append(said.getvalue())
        self.assertEqual(out[0], out[1])
        self.assertIn(str(3 ** 30 + 3 ** 60), out[0])
        self.assertIn("index 2 is outside", out[0])

    def test_without_it(self):
        with tempfile.TemporaryDirectory() as room:
            self.both("/none", room)

    def test_with_it(self):
        from groundlang.start import machinery
        tool = machinery()[0]
        if not tool:
            self.skipTest("no Blood here")
        with tempfile.TemporaryDirectory() as room:
            self.both(tool, room)

    def test_what_cannot_be_translated(self):
        from groundlang import cli, native
        for code in ('show "a" + "b"', "show {a: 1}.a", "show sum([0.1, 0.2])", "let x = [1]\nshow map(x, y -> y / 2.0 // 1)"):
            with self.assertRaises(native.No, msg=code):
                native.Program(0, cli.prepare("x", code)).whole(cli.prepare("x", code).body)


if __name__ == "__main__":
    unittest.main()
