"""Random programs: both engines must agree, and no guess may lose its mark. Usage: python -m tests.fuzz [COUNT] [SEED]"""
import contextlib
import io
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from groundlang import cli, hot  # noqa: E402
from groundlang.check import UNITS  # noqa: E402

# hide() keeps the checker from knowing the kind, so mistakes survive until the program runs.
HEAD = """shape Thing = {a: number 0..5, b: text, d: any} where a < 4 or len(b) > 2
fn hide(x)
  example hide(1) is 1
  return x
end hide
fn add(a, b = 2)
  example add(1) is 3
  return a + b
end add
fn both(x: number, y: [number] = [1]) -> number
  example both(1) is 2
  return x + len(y)
end both
fn kept(n: number -5..5) -> any
  ensures result != 3
  ensures kind(result) != "bool"
  example kept(1) is 1
  if n < 0
    return table.b
  end if
  return n
end kept
fn down(n)
  example down(0) is 0
  if n <= 0
    return n
  end if
  return down(n - 1) + 1
end down
let table = {a: 1, b: "two", c: [1, 2, 3], d: none}
"""

WORD = "'[a-z]+'"


KINDS = ["[Thing by a]", "{*: number 0..2}", "{*: any}", "int", "number 0..3", "text", "[text]", "[int]", "Thing", "Thing?", '"two" | "a"', "bool", "[number?]", "any"]


class Gen:
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.n = 0

    def atom(self, names):
        r = self.r
        return r.choice(names) if names and r.random() < 0.4 else (lambda x: f"hide({x})" if r.random() < 0.8 else x)(self.literal())

    def literal(self):
        r = self.r
        return r.choice([str(r.randint(-3, 9)), '"' + r.choice(["", "a", "b7", "x y"]) + '"', "true", "false", "none", "[1, 2]", "[]", "2.5", "{a: 1}", "table", "[3, 1, 2]", '"a"', "1", "2"])

    def expr(self, names, depth=0):
        r = self.r
        if depth > 3 or r.random() < 0.25:
            return self.atom(names)
        e = lambda: self.expr(names, depth + 1)
        self.n += 1
        p = r.choice([f"p{self.n}", f"p{self.n}", "text", "sort"] + names)
        inner = lambda: self.expr(names + [p], depth + 2)
        return r.choice([
            lambda: f"({e()} {r.choice(['+', '-', '*', '/', '//', '%'])} {e()})", lambda: f"({e()} {r.choice(['==', '!=', '<', '<=', '>', '>='])} {e()})",
            lambda: f"hide({e()})", lambda: f"({e()} ?? {e()})", lambda: f"(try {e()}).ok", lambda: f'"<{{{self.atom(names)}}}>"',
            lambda: f"(if hide({e()} == {e()}) then {e()} else {e()})", lambda: f"(hide({e()}) and {e()})", lambda: f"(not hide({e()}))",
            lambda: f"map(hide({e()}), {p} -> {inner()})", lambda: f"filter([1, 2, 3], {p} -> {inner()})", lambda: f"any([1, 2], {p} -> hide({inner()}))",
            lambda: f"hide({p} -> {inner()})({e()})", lambda: f"sort([3, 1, 2], {p} -> {inner()})", lambda: f"table.{r.choice('abcdz')}", lambda: f"(table.{r.choice('abcz')} ?? {e()})",
            lambda: f"hide({e()})[{e()}]", lambda: f"hide({e()})[{r.randint(0, 2)}:]", lambda: f"len(hide({e()}))", lambda: f"(hide({e()}) as {r.choice(KINDS)})", lambda: f"(hide({e()}) as {r.choice(KINDS)})", lambda: f"{r.choice(['only', 'max_by', 'min_by', 'key_by', 'group_by', 'count_by', 'sum', 'count'])}(hide({e()}), {p} -> {inner()})".replace("only(", "max_by("), lambda: f"only(hide({e()}))", lambda: f"{r.choice(['all', 'any'])}(hide([{e()}, {e()} == {e()}]))", lambda: f"kept({e()})", lambda: f"kept(hide({r.randint(-7, 7)}))", lambda: f"add({e()})", lambda: f"add({e()}, b: {e()})", lambda: f"both(hide({e()}), hide({e()}))",
            lambda: f"down(hide({r.randint(0, 5)}))", lambda: f"({e()} in hide({e()}))", lambda: f"[{e()}, {e()}]", lambda: f"{{k: {e()}, j: {e()}}}.k", lambda: f"text({e()})", lambda: f"number({e()})", lambda: f"(hide({e()}) matches '[a-z]\\d')",
            lambda: f"push(hide({e()}), {e()})", lambda: f"unique([{e()}, {e()}])",
            lambda: f"find(hide({e()}), hide({e()}))", lambda: f"match(hide({e()}), hide({r.choice([WORD, e()])})).text", lambda: f"{r.choice(['min', 'max'])}({e()}, {e()})", lambda: f"max(hide({e()}))",
            lambda: f"match_replace(hide({e()}), '[ab]', hide({e()}))", lambda: f"split(hide({e()}))",
        ])()

    def block(self, names, changing, pad, depth, loop):
        r, out, names, changing = self.r, [], list(names), list(changing)
        for _ in range(r.randint(1, 4)):
            self.n += 1
            v = f"v{self.n}" if r.random() < 0.9 else r.choice(["lines", "find", "sum"])
            kind = r.choice(["let", "var", "set", "set", "show", "show", "if", "for", "while", "jump", "put", "require"])
            sp = "  " * pad
            if kind in ("let", "var"):
                spec = r.choice(["", "", "", ": number", ": number 0..3", ": number?", ": [number 0..]", ": any", ": Thing", ": int"])
                out.append(f"{sp}{kind} {v}{spec} = {self.expr(names)}")
                names.append(v)
                if kind == "var":
                    changing.append(v)
            elif kind == "set" and changing:
                out.append(f"{sp}{r.choice(changing)} {r.choice(['=', '=', '+='])} {self.expr(names)}")
            elif kind == "show":
                out.append(f"{sp}show {self.expr(names)}" + (f" upto {r.randint(0, 3)}" if r.random() < 0.3 else ""))
            elif kind == "require":
                out.append(f'{sp}require hide({self.expr(names)} != {self.expr(names)}), "no"')
            elif kind == "put" and names:
                out.append(f"{sp}{r.choice(names)}[{self.atom(names)}] = {self.expr(names)}")
            elif kind == "jump" and loop:
                out.append(f"{sp}if hide({self.expr(names)} == {self.atom(names)})\n{sp}  {r.choice(['break', 'continue'])}\n{sp}end if")
            elif kind == "if" and depth < 3:
                out.append(f"{sp}if hide({self.expr(names)} == {self.expr(names)})\n{self.block(names, changing, pad + 1, depth + 1, loop)}\n{sp}else\n{self.block(names, changing, pad + 1, depth + 1, loop)}\n{sp}end if")
            elif kind == "for" and depth < 3:
                two = r.random() < 0.3
                source = r.choice(["range(3)", "[1, 2]", f"hide({self.expr(names)})", "table"]) if two else r.choice(["range(3)", "[1, \"a\"]", f"hide({self.expr(names)})"])
                mine = [v, v + "b"] if two else [v]
                out.append(f"{sp}for {', '.join(mine)} in {source}\n{self.block(names + mine, changing, pad + 1, depth + 1, True)}\n{sp}end for")
            elif kind == "while" and depth < 3:
                out.append(f"{sp}var {v} = 0\n{sp}while {v} < {r.randint(1, 4)} upto {r.randint(1, 5)}\n{sp}  {v} += 1\n{self.block(names + [v], changing, pad + 1, depth + 1, True)}\n{sp}end while")
        return "\n".join(out)

    def program(self):
        body = self.block([], [], 0, 0, False)
        if self.r.random() < 0.5:
            fn = f"fn work(q) effect\n{self.block(['q'], [], 1, 0, False)}\n  return q\nend work\n"
            body = fn + body + f"\nshow work({self.atom([])})"
        return HEAD + body + '\nshow "end"\n'


def outcome(src, reference, words=False):
    UNITS.clear()
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            unit = cli.prepare("fuzz", src)
        except cli.Stop as s:
            return "static", [p.message for p in s.found]
        code = cli.execute(unit, reference=reference)
    first = err.getvalue().split("\n")[0].split(": ")
    if first[1:2] == ["depth"]:  # a list that contains itself: both stop, but how much is printed before may differ
        return code, "", first[:2]
    return code, out.getvalue(), first if words else first[:2]  # the wording may differ, the place and the sort of error may not


class Knowing(Gen):
    """Programs in which much is known beforehand, so that compiler.py leaves tests out."""

    def literal(self):
        return self.r.choice([super().literal(), super().literal(), "[]", "[1, 2]", "[4, 5, 6]", "{a: 1, b: 2}", "{}", '["x", "y"]', "[[1, 2], [3]]",
                              '[{n: 1, s: "a"}, {n: 2, s: "b"}]', "range(4)", 'split("a b c")'])

    def atom(self, names):
        r = self.r
        return r.choice(names) if names and r.random() < 0.6 else self.literal() if r.random() < 0.75 else f"hide({self.literal()})"

    def block(self, names, changing, pad, depth, loop):
        out = super().block(names, changing, pad, depth, loop)
        if names and self.r.random() < 0.5:
            sp, x = "  " * pad, self.r.choice(names)
            out += "\n" + self.r.choice([f"{sp}push({x}, {self.expr(names, 2)})", f"{sp}{x}[0] = {self.expr(names, 2)}", f"{sp}{x}.a = {self.expr(names, 2)}", f"{sp}show {x}[0]", f"{sp}show {x}"])
        return out


class Loops:
    """Whole numbers, lists of lists and loops: what compiler.once, compiler.ahead and the shifts rewrite.
    Indexes run past the end now and then, and the failure must be the same one, at the same place."""

    def __init__(self, seed):
        self.r = random.Random(seed)

    def number(self, names, depth=0):
        r = self.r
        if depth > 2 or r.random() < 0.3:
            return r.choice([*names, *names, str(r.randint(-3, 9))])
        a, b = self.number(names, depth + 1), self.number(names, depth + 1)
        return r.choice([f"({a} + {b})", f"({a} - {b})", f"({a} * {b})", f"({a}) % {r.choice([1, 2, 3, 4, 8, 10])}", f"(({a}) // {r.choice([1, 2, 3, 4, 16])})",
                         f"xs[({a}) % 5]", f"xs[{r.choice(names)} + {r.randint(1, 2)}]", f"ys[{r.choice(names)}][{r.choice(names)}]", f"ys[{r.choice(names)}][{r.choice(names)} + 1]"])

    def test(self, names):
        a, b = self.number(names, 1), self.number(names, 1)
        one = f"{a} {self.r.choice(['<', '>', '==', '!=', '<='])} {b}"
        return self.r.choice([one, one, f"({a}) % 2 == 0", f"({a}) % 4 != 0", f"{one} and {b} > 0", f"{one} or {a} == 0", f"not ({one})"])

    def block(self, names, pad, depth):
        r, out = self.r, []
        for _ in range(r.randint(1, 3)):
            i, k = r.choice(names), r.randint(0, 2)
            what = r.randint(0, 9 if depth < 3 else 4)
            if what == 0:
                out += [f"t = t + {self.number(names)}"]
            elif what == 1:
                out += [f"t = t + ys[{r.choice(names)}][{r.choice(names)}] * ys[{r.choice(names)}][{r.choice(names)}]"]
            elif what == 2:
                out += [f"xs[{i} + {k}] = {self.number(names)}"]
            elif what == 3:
                out += [f"if xs[{i}] {r.choice('<>')} xs[{i} + 1]", f"  let keep{depth}{len(out)} = xs[{i}]", f"  xs[{i}] = xs[{i} + 1]", f"  xs[{i} + 1] = keep{depth}{len(out)}", "end if"]
            elif what == 4:
                out += [f"if {self.test(names)}", *["  " + x for x in (f"t = xs[{i} + 1] + xs[{i} + 1]", f"u = u + 1", f"xs[{i} + 1] = t")[r.randint(0, 2):]], *r.choice([["else", f"  t = {self.number(names)}"], []]), "end if"]
            elif what == 5:
                out += [f"while {self.test([*names, 'u'])} upto 4", "  u = u + 1", *self.block([*names, "u"], "  ", depth + 1), "end while"]
            elif what == 6:
                out += [r.choice([f"if xs[u + 1] > {self.number(names)}", f"if t {r.choice('<>')} u or xs[u + 1] > 0", f"if t < 5 and u + 1 < len(xs) and xs[u + 1] > 0"]), *["  " + x for x in r.sample(["u = u + 1", "t = xs[u + 1]", "xs[u + 1] = t", "t = t + xs[u + 1]"], 3)], "end if"]
            elif what == 7:
                new, one = "ijkmn"[depth], lambda: r.choice([f"xs[{r.choice(names)}]", f"xs[{new}]", f"ys[{r.choice(names)}][{new}]", f"ys[{new}][{r.choice(names)}]", f"ys[u][{new}]", f"xs[{r.choice('tu')} + 1]"])
                out += [f"for {new} in range({r.choice('nu')})", f"  {r.choice('ttu')} = {r.choice('tu')} + {one()} * {one()}", "end for"]
            else:
                new = "ijkmn"[depth]
                out += [f"for {new} in range({r.choice(['n', 'n', '3', 'u'])})", *self.block([*names, new], "  ", depth + 1), f"end for"]
        return [pad + x for x in out]

    def program(self):
        size, r = self.r.randint(0, 5), self.r
        body = "\n".join(self.block(["n", "u"], "  ", 0))
        rows = [[r.randint(-9, 9) for _ in range(size + (r.random() < 0.1))] for _ in range(size)]
        return f"""fn work(n: int, start: [int], ys: [[int]])
  example work(0, [], []) is work(0, [], [])
  var xs = map(start, x -> x)
  var t = 0
  var u = 0
{body}
  return [t, u, xs]
end work
show work({size}, {[r.randint(-9, 9) for _ in range(size + r.randint(0, 3))]}, {rows})
"""


class Grids:
    """Lists and maps inside others that are changed in place, `g[r][c] = x`, also through a second name; and conditions
    that look into them. What facts.py follows, and what compiler.hopeful leaves unchecked."""

    def __init__(self, seed):
        self.r = random.Random(seed)

    def spot(self, names):
        r = self.r
        return r.choice([*names, *names, *names, str(r.randint(-1, 3)), f"{r.choice(names)} + 1", f"{r.choice(names)} - 1", f"({r.choice(names)} + {r.choice(names)}) % 3"])

    def value(self, names, depth=0):
        r = self.r
        return r.choice([f"g[{self.spot(names)}][{self.spot(names)}]", f"h[{self.spot(names)}][{self.spot(names)}]", f"m.a[{self.spot(names)}]", f'm["a"][{self.spot(names)}]', f"k[{self.spot(names)}]", self.spot(names),
                         r.choice(["true", '"x"', "2.5", "none", "g[0]", "[1, 2]"]) if r.random() < 0.15 else str(r.randint(0, 5)), "t", f"len(g[{self.spot(names)}])", *([f"({self.value(names, 1)} {r.choice('+-*')} {self.value(names, 1)})"] * 3 if not depth else [])])

    def test(self, names):
        r = self.r
        parts = [r.choice([f"{self.value(names)} {r.choice(['<', '>', '==', '!=', '>='])} {self.value(names)}", f"{r.choice(names)} < len({r.choice('gh')})", f"{r.choice(names)} >= 0", f"{self.spot(names)} in k", f"not ({self.value(names)} == 1)"]) for _ in range(r.randint(1, 4))]
        return "".join(p + (f" {r.choice(['and', 'and', 'or'])} " if i < len(parts) - 1 else "") for i, p in enumerate(parts))

    def block(self, names, pad, depth):
        r, out = self.r, []
        for n in range(r.randint(1, 4)):
            what = r.randint(0, 13 if depth < 3 else 8)
            own = f"r{depth}{n}{len(names)}"
            if what < 3:
                out += [f"{r.choice('ggh')}[{self.spot(names)}][{self.spot(names)}] = {self.value(names)}"]
            elif what == 3:
                out += [r.choice([f"m.a[{self.spot(names)}] = {self.value(names)}", f"k[{self.spot(names)}] = {self.value(names)}", f"push(g[{self.spot(names)}], {self.value(names)})", f"push(m.a, {self.value(names)})", f"m.b = {self.value(names)}"])]
            elif what == 4 and r.random() < 0.3:
                out += [f"let {own} = {r.choice(['g[0]', 'h[1]', 'm.a', 'g', 'reverse(g)', '[g[0]]'])}", r.choice([f"{own}[0] = {self.value(names)}", f"push({own}, {self.value(names)})", f"push(g, {own})", f"show {own}"])]
            elif what == 5 and r.random() < 0.4:
                out += [r.choice(["push(g, [1, 2, 3])", "g[1] = [t, t]", "push(h, g[0])", f"g[{self.spot(names)}] = {self.value(names)}", "g = map(range(0, 3), a -> [a, t])", "h = g"])]
            elif what == 6:
                out += [f"let {own} = {self.test(names)}", f"show {own}"]
            elif what in (4, 5, 7):
                out += [f"t = {self.value(names)}"]
            elif what == 8:
                out += [f"t = {self.value(names)} ?? 7" if r.random() < 0.5 else f"t = if {self.test(names)} then {self.value(names)} else {self.value(names)}"]
            elif what < 11:
                out += [f"if {self.test(names)}", *self.block(names, "  ", depth + 1), *([f"elif {self.test(names)}", *self.block(names, "  ", depth + 1)] if r.random() < 0.3 else []), "end if"]
            elif what == 11:
                out += [f"while {self.test(names)} upto 3", *self.block(names, "  ", depth + 1), "end while"]
            else:
                new = "abcd"[depth]
                out += [f"for {new} in {r.choice(['range(0, 3)', 'range(0, 2)', 'range(0, len(g))', 'k'])}", *self.block([*names, new], "  ", depth + 1), "end for"]
        return [pad + x for x in out]

    def program(self):
        r = self.r
        grid = r.choice(["[[0 for c in range(0, 3)] for r in range(0, 3)]", "[[1, 2, 3], [4, 5, 6], [7, 8, 9]]", "map(range(0, 3), r -> [r, 0, 1])", "[[false, false], [false, true]]", "[]"])
        other = r.choice([grid, "[split(\"a b c\"), split(\"d e f\")]", "{0: [1, 2, 3], 1: [4, 5, 6]}", "[{0: 1}, {1: 2}]"])
        body = "\n".join(self.block(["n"], "  ", 0))
        return f"""fn work(n) effect
  var g = {grid}
  var h = {other}
  let m = {{a: [1, 2, 3], b: 0}}
  let k = [0, 1, 2]
  var t = {r.choice(['0', '0', '1.5', 'true'])}
{body}
  show [g, h, m, k, t]
  return t
end work
show work({r.choice(['0', '1', '1', '2'])})
"""


class Walks:
    """Programs that go through a text or a list by position, look in the middle, and get lists from functions of their own:
    limits that are not counted, one look for `if`/`elif`, `a <= x <= b`, whose list it is, two-sided `max`."""

    def __init__(self, seed):
        self.r = random.Random(seed)

    def at(self):
        return self.r.choice(["i", "i", "i", "i + 1", "i - 1", "j", "i + j", "0", "-1", "i % 3", "j // 2", "(i + j) % 4"])

    def of(self, kind, depth=0):
        r = self.r
        if r.random() < 0.02:
            kind = {"int": "text", "text": "int"}[kind]
        if kind == "text":
            return r.choice([f"s[{self.at()}]", "s[i]", "ws[i]", "WORD[t % 4]", f"WORD[{self.at()}]", "c", "c", '"b"', '"5"', f"ws[{self.at()}]", '""', 'upper(c)', '"{i}"'])
        return r.choice([f"xs[{self.at()}]", "xs[i % len(xs)]", "j", f"g[{r.choice('01i')}][{self.at()}]", "i", "j", "t", "len(s)", "len(xs)", "BIG", str(r.randint(-2, 9)), f"p.n", 'number("12")', "(number(s[i]) ?? 3)", f'find(WORD, {self.of("text", 1) if not depth else "c"})',
                         *([f"({self.of('int', 1)} {r.choice('+-*')} {self.of('int', 1)})", f"{r.choice(['max', 'min'])}({self.of('int', 1)}, {self.of('int', 1)})", f"{r.choice(['max', 'min'])}(1.5, {self.of('int', 1)})"] * 2 if not depth else [])])

    def test(self):
        r = self.r
        kind = r.choice(["int", "text"])
        a, low, high = self.of(kind), *((str(r.randint(-1, 3)), str(r.randint(2, 6))) if kind == "int" else ('"a"', '"d"'))
        return r.choice([f"{a} {r.choice(['<', '>', '==', '!=', '>='])} {self.of(kind)}", f"{a} >= {low} and {a} <= {high}", f"{a} < {high} and {a} > {low}", f"{a} >= {low} and {self.of(kind)} <= {high}",
                         f"i + 1 < len(s) and {a} >= {low} and {a} < {high}", f"{a} == {low} or {a} == {high}", "i < len(xs)"])

    def chain(self, pad, depth):
        r, e = self.r, self.r.choice(["xs[i]", "xs[j]", "s[i]", "ws[i]", "xs[t]"])
        value = (lambda: str(r.randint(0, 5))) if e[0] == "x" else lambda: r.choice(['"a"', '"b"', '"5"'])
        out = []
        for n in range(r.randint(2, 3)):
            out += [f"{'elif' if n else 'if'} {e} {r.choice(['==', '<', '>'])} {value()}" + r.choice(["", "", f" and {e} != {value()}"]), *self.block("  ", depth + 1)]
        return out + r.choice([["end if"], ["else", *self.block("  ", depth + 1), "end if"]])

    def loop(self, depth):
        r = self.r
        v, size = r.choice("ij"), r.choice(["len(s)", "len(s)", "len(xs)", "BIG", "t", "9"])
        first = r.choice([f"{v} < {size}", f"{v} < {size}", f"{v} + 1 < {size}", f"{v} <= {size}", f"{size} > {v}"])
        step = r.choice([f"{v} += 1"] * 5 + [f"{v} = {v} + 2", f"{v} += 0", f"{v} -= 1", f"{v} = {v} + t", "t += 1"])
        body = self.block("  ", depth + 1)
        body.insert(r.choice([0, len(body)]) if r.random() < 0.3 else len(body), "  " + step)
        return [f"while {first}{r.choice(['', '', f' and {self.test()}'])} upto {size if r.random() < 0.8 else r.choice(['3', 'len(xs)', 'len(s)'])}", *body, "end while"]

    def block(self, pad, depth):
        r, out = self.r, []
        for _ in range(r.randint(1, 3)):
            what = r.randint(0, 16 if depth < 3 else 9)
            if what < 2:
                out += [f"t = {self.of('int')}"]
            elif what == 2:
                out += [f"c = {self.of('text')}"]
            elif what == 3:
                out += [r.choice([f"push(xs, {self.of('int')})", f"push(ws, {self.of('text')})", f"push(g[{r.choice('01i')}], {self.of('int')})", f"push(seen[c], {self.of('int')})"])]
            elif what == 4:
                out += [r.choice([f"xs[{self.at()}] = {self.of('int')}", f"g[{r.choice('01i')}][{self.at()}] = {self.of('int')}"])]
            elif what == 5:
                out += [r.choice(["i += 1", "j += 1", "j = i", "i = 0", "s = s + c", "let ys = xs", "p.n = t", "g = given(g)", "xs = given(xs)", "g = made(3)", "xs = first(g)", "ws = split(s, \"\")", "xs = made(2)[1]"])]
            elif what == 6:
                out += [f"if c not in seen", "  seen[c] = []", "end if", f"push(seen[c], {self.of('int')})"]
            elif what == 7:
                out += [f"if c not in tree", "  tree[c] = {}", "end if", f"tree[c][{r.choice(['c', 's', 'ws[0]'])}] = {self.of('int')}"]
            elif what == 8:
                out += [r.choice(["show xs", "show c", "break", "continue", f"return {self.of('int')}"])] if r.random() < 0.3 else [f"show {self.of(r.choice(['int', 'text']))}"]
            elif what == 9:
                out += [f"t = if {self.test()} then {self.of('int')} else {self.of('int')}"]
            elif what < 12:
                out += [f"if {self.test()}", *self.block("  ", depth + 1), "end if"]
            elif what < 14:
                out += self.chain(pad, depth)
            else:
                out += self.loop(depth)
        if not depth:
            out = [x for x in out if x.strip() not in ("break", "continue")]
        return [pad + x for x in out]

    def program(self):
        r = self.r
        body = "\n".join(self.block("  ", 0) + ["  " + x for x in self.loop(0)] + self.block("  ", 0))
        # `break` and `continue` only make sense inside a loop
        lines, open_loops, kept = body.split("\n"), 0, []
        for line in lines:
            word = line.strip()
            open_loops += word.startswith("while ") - (word == "end while")
            kept.append(line.replace("break", "t = 1").replace("continue", "t = 2") if word in ("break", "continue") and not open_loops else line)
        body = "\n".join(kept)
        return f"""let WORD = "abcd5"
let BIG = {r.choice(['4', '6', '2.5'])}
fn given(xs)
  example given(1) is 1
  return xs
end given
fn first(g)
  example first([1]) is 1
  return g[0]
end first
fn made(n: int)
  example made(1) is [[0, 1]]
  {r.choice(["return [[0, 1] for r in range(0, n)]", "let row = [0, 1]" + chr(10) + "  return [row for r in range(0, n)]", "let out = []" + chr(10) + "  for r in range(0, n)" + chr(10) + "    push(out, [0, 1])" + chr(10) + "  end for" + chr(10) + "  return out"])}
end made
fn work(told: text, start_xs: [int], start: int) effect
  var s = told
  var xs = start_xs
  var g = {r.choice(['made(3)', 'made(3)', '[xs, xs]', '[[1, 2, 3], [3, 4]]'])}
  var ws = split(s, "")
  let seen = {{}}
  let tree = {{}}
  let p = {{n: 1}}
  var c = {r.choice(['s[0]', '"a"', '""'])}
  var t = 0
  var i = {r.choice(['0', '0', '0', '1', '-1', 'start'])}
  var j = {r.choice(['0', '2'])}
{body}
  show [g, xs, ws, seen, tree, i, j, c]
  return t
end work
show work({r.choice(['"abca5bd"', '"5abc1"', '"bcab"', '""'])}, {r.choice(['[1, 2, 3, 4, 2, 0, 3]', '[2]', '[5, 0, 1, 2]'])}, {r.choice(['0', '1'])})
{r.choice(['', 'show work("ab", [1], 0)', 'show work("ab", [1], 2.5)'])}
"""


class Shared:
    """Lists and maps that functions, globals and each other hold together, trees with `none`, effects, lambdas over them:
    what flow.py follows through the whole program."""

    def __init__(self, seed):
        self.r = random.Random(seed)

    def box(self, names):
        """Something that is probably a map like the ones `new` makes, or `none`."""
        r = self.r
        return r.choice([*names, *names, "ROOT", "ALL[0]", f"ALL[{r.choice('012')}]", f"{r.choice(names)}.next", f"{r.choice(names)}.next", "last(ALL)", "one(ROOT)", 'BY["a"]', f"max_by(ALL, q -> q.n)", *(["none"] if r.random() < 0.1 else [])])

    def value(self, names, depth=0):
        r = self.r
        if r.random() < 0.03:
            return r.choice(["true", '"z"', "2.5", "none", "[1]"])
        return r.choice([f"{self.box(names)}.n", f"{self.box(names)}.n", f'{self.box(names)}["n"]', f"{self.box(names)}.log[0]", f"len({self.box(names)}.log)", "PAIR[0]", "n", str(r.randint(0, 9)), f"sum({self.box(names)}.log)", "sum(ALL, q -> q.n)", "sum([q.n for q in ALL])",
                         *([f"({self.value(names, 1)} {r.choice('+-*')} {self.value(names, 1)})", f"max({self.value(names, 1)}, {self.value(names, 1)}, 1)", f"min({self.value(names, 1)}, 5)", f"deep({self.box(names)})"] * 2 if depth == 0 else [])])

    def word(self, names):
        return self.r.choice([f"{self.box(names)}.name", "PAIR[1]", '"w"', f"{self.box(names)}.tag", '"{n}"'])

    def test(self, names):
        r = self.r
        return r.choice([f"{self.value(names)} {r.choice(['<', '>', '==', '>='])} {self.value(names)}", f"{self.box(names)} == none", f"{r.choice(names)}.next != none", f"{self.word(names)} == {self.word(names)}", f"{r.choice(names)}.next != none and {r.choice(names)}.next.n > {self.value(names)}", f"len(ALL) > {r.randint(0, 4)}"])

    def block(self, names, pad, depth):
        r, out = self.r, []
        for k in range(r.randint(1, 4)):
            what, a, b = r.randint(0, 15 if depth < 3 else 9), self.box(names), self.box(names)
            if what < 2:
                out += [f"{a}.n = {self.value(names)}"]
            elif what == 2:
                out += [f"{a}.n {r.choice(['+=', '-='])} {self.value(names)}"]
            elif what == 3:
                out += [f"{a}.next = {b}"] if r.random() < 0.6 else [f"{a}.next = new({self.value(names)}, {self.word(names)})"]
            elif what == 4:
                out += [r.choice([f"push({a}.log, {self.value(names)})", f"push(ALL, new({self.value(names)}, {self.word(names)}))", f"push(ALL, {a})", f"{a}.log[0] = {self.value(names)}", f"{a}.log = {b}.log", f"PAIR[0] = {self.value(names)}"])]
            elif what == 5:
                out += [r.choice([f"BY[{self.word(names)}] = {a}", f"{a}.tag = {self.word(names)}", f"BY.a = {a}", f'{a}["n"] = {self.value(names)}'])]
            elif what == 6:
                out += [f"show {r.choice([self.value(names), self.word(names)])}"]
            elif what == 7:
                own = f"v{depth}{k}{len(names)}"
                out += [f"let {own} = {a}", f"show {own}.n", f"{own}.n = {self.value([*names, own])}"]
            elif what == 8:
                out += [r.choice([f"touch({a}, {self.value(names)})", f"touch({a}, 1)", f"swap({a}, {b})", f"let kept{depth}{k} = [q for q in ALL if q.n > 1]", f"show map(ALL, q -> q.n + 1)", f"show count(ALL, q -> q.next == none)", f"show {a}.n ?? 3", f"show try {a}.n"])]
            elif what == 9:
                out += [f"show if {self.test(names)} then {self.value(names)} else {self.value(names)}"]
            elif what < 13:
                out += [f"if {self.test(names)}", *self.block(names, "  ", depth + 1), *(["else", *self.block(names, "  ", depth + 1)] if r.random() < 0.4 else []), "end if"]
            elif what == 13:
                new = f"q{depth}"
                out += [f"for {new} in {r.choice(['ALL', 'ALL', 'values(BY)', '[ROOT, ROOT.next]'])}", *self.block([*names, new], "  ", depth + 1), "end for"]
            elif what == 14:
                new = f"w{depth}"
                out += [f"var {new} = {a}", f"while {new} != none upto {r.choice(['3', '5', 'len(ALL)'])}", *self.block([*names, new], "  ", depth + 1), f"  {new} = {new}.next", "end while"]
            else:
                out += [f"for i, x in {r.choice(['ALL', 'BY', a + '.log'])}", f"  show [i, {r.choice(['x', 'x.n', 'i'])}]", "end for"]
        return [pad + x for x in out]

    def program(self):
        r = self.r
        first, second = "\n".join(self.block(["a", "b"], "  ", 1)).replace("swap(", "touch("), "\n".join(self.block(["ROOT"], "", 0))
        second = second.replace(" n)", " 2)").replace("(n ", "(2 ").replace(" n ", " 2 ").replace("{n}", "{2}")
        return f"""let ROOT = {{name: "root", n: 5, next: none, log: [1], tag: "t"}}
let PAIR = [{r.choice(['3', '3', '1.5'])}, "p"]
let ALL = [ROOT, {{name: "b", n: 2, next: {r.choice(['none', 'ROOT'])}, log: [{r.choice(['', '4, 5'])}], tag: "t"}}]
let BY = {{a: ROOT}}
let n = 2
fn new(n, name) effect
  return {{name: name, n: n, next: {r.choice(['none', 'none', 'ROOT'])}, log: [n], tag: {r.choice(['"new"', 'none', 'name'])}}}
end new
fn last(xs)
  example last([1]) is 1
  return xs[-1]
end last
fn one(x)
  example one(1) is 1
  if x == none
    return {r.choice(['none', '0'])}
  end if
  return x
end one
fn deep(x)
  example deep(none) is 0
  if x == none or {r.choice(['x.n > 4', 'x.next == x', 'x.n == 5'])}
    return 0
  end if
  return 1 + max(deep(x.next), {r.choice(['deep(x.next)', 'x.n', '0'])})
end deep
fn touch(x, v) effect
  {r.choice(['x.n = v', 'x.n += v', 'push(x.log, v)', 'x.log[0] = v', 'x.next = {name: "t", n: v, next: none, log: [v], tag: "u"}'])}
end touch
fn swap(a, b) effect
  let n = {r.choice(['1', 'a.n'])}
{first}
end swap
{second}
{r.choice(['swap(ROOT, ALL[1])', 'swap(ALL[1], ROOT)', 'swap(ROOT, ROOT)'])}
show [len(ALL), PAIR, ROOT.n, ROOT.log, ALL[1].n]
"""


def true_of(v, t):
    """Is what facts.py says about a value so?"""
    if t is None:
        return True
    if t.__class__ is str:
        return {"int": lambda: v.__class__ is int, "number": lambda: v.__class__ in (int, float), "function": lambda: callable(v), "text": lambda: v.__class__ is str,
                "bool": lambda: v.__class__ is bool, "none": lambda: v is None, "never": lambda: False}[t]()
    if t[0] == "list":
        return v.__class__ is list and all(true_of(x, t[1]) for x in v[:50])
    if t[0] == "map":
        return v.__class__ is dict and all(true_of(k, t[1]) and true_of(x, t[2]) for k, x in v.items())
    return v.__class__ is dict and all(k in v and true_of(v[k], x) for k, x in t[1])


def facts(count=2000, seed=0):
    """Test, while programs run, everything facts.py claims about their expressions."""
    from groundlang import compiler, runtime
    wrong, tested, plain = [], 0, compiler.Compiler.expr

    def test(v, t):
        nonlocal tested
        tested += 1
        if not true_of(v, t):
            wrong.append((repr(v)[:80], t))
        return v

    def expr(self, e):
        source, t = plain(self, e), self.type(e)
        return source if t is None else f"_test({source}, {t!r})"
    keep = compiler.Compiler.simple
    compiler.Compiler.expr, compiler.Compiler.simple, runtime.RUNTIME["_test"] = expr, lambda self, e: False, test
    try:
        for i in range(seed, seed + count):
            src = (Grids, Knowing, Walks, Shared)[i % 4](i).program()
            outcome(src, False, True)
            if wrong:
                print(f"seed {i}: {wrong[:3]}\n{src}")
                return 1
    finally:
        compiler.Compiler.expr, compiler.Compiler.simple = plain, keep
        del runtime.RUNTIME["_test"]
    print(f"{tested} claims of facts.py were true in {count} programs")
    return 0


def leaks(count=2000, seed=0):
    """Change only the guess: a line without a [guess] mark must not change."""
    both = 0
    for i in range(seed, seed + count):
        runs = []
        for value in ("1", "4"):
            g = Gen(i)
            body = g.block(["secret"], [], 0, 0, False)
            if i % 2:
                body = f"fn work(q) effect\n{g.block(['q'], [], 1, 0, False)}\n  if hide(q == 1)\n    return 0\n  end if\n{g.block(['q'], [], 1, 0, False)}\n  return 5\nend work\n{body}\nshow work(secret)"
            src = f'{HEAD}let secret = guess {value} because "g"\n{body}\nshow "end"\n'
            runs.append((src, outcome(src, True)))
        (src, a), (_, b) = runs
        if a[0] == b[0] == 0:
            both += 1
            plain = [[x for x in out.split("\n\nThis output rests")[0].strip().split("\n") if "[guess" not in x and "not shown" not in x] for out in (a[1], b[1])]
            if plain[0] != plain[1]:
                print(f"seed {i} leaks a guess\n{src}\nwith 1: {a[1]}\nwith 4: {b[1]}")
                return 1
    print(f"no guess leaked in {both} of {count} programs that ran to the end")
    return 0


def speed(count=2000, seed=0):
    """The guess-free parts of a program run as Python; that must change nothing."""
    keep, hot.HOT, used = hot.HOT, 0, 0
    run = hot.Heat.run

    def counted(self, native, args):
        nonlocal used
        done = run(self, native, args)
        used += done[0]
        return done
    hot.Heat.run = counted
    try:
        for i in range(seed, seed + count):
            src = Gen(i).program()
            at = src.index("let table")
            src = src[:at] + 'let secret = guess 2 because "g"\n' + src[at:]
            if i % 3:  # let the guess take part
                src = src.replace("hide(2)", "hide(secret)").replace("hide(1)", "hide(secret)", 2).replace("example hide(secret)", "example hide(1)")
            a, b = outcome(src, False), outcome(src, True)
            if a != b:
                print(f"seed {i} differs\n{src}\nfast:      {a}\nreference: {b}")
                return 1
    finally:
        hot.HOT, hot.Heat.run = keep, run
    print(f"{count} programs with a guess agree; {used} parts of them ran as Python")
    return 0


def main(count=2000, seed=0, make=Gen):
    seen = {"static": 0, 0: 0, 1: 0}
    for i in range(seed, seed + count):
        src = make(i).program()
        a, b = outcome(src, False, make in (Loops, Grids, Walks, Shared)), outcome(src, True, make in (Loops, Grids, Walks, Shared))
        seen[a[0]] += 1
        endless = make is Shared and all(x[0] == 1 and x[2][1:2] == ["depth"] for x in (a, b))  # which call was one too many is not settled
        if a != b and not endless:
            print(f"seed {i} differs\n{src}\ncompiled:  {a}\nreference: {b}")
            return 1
    print(f"{count} programs agree: {seen[0]} ran to the end, {seen[1]} stopped with an error, {seen['static']} were refused")
    return 0


if __name__ == "__main__":
    numbers = list(map(int, sys.argv[1:]))
    sys.exit(main(*numbers) or main(*(numbers + [2000, 0][len(numbers):]), Knowing) or main(*(numbers + [2000, 0][len(numbers):]), Loops) or main(*(numbers + [2000, 0][len(numbers):]), Grids) or main(*(numbers + [2000, 0][len(numbers):]), Walks) or main(*(numbers + [2000, 0][len(numbers):]), Shared) or facts(*numbers) or speed(*numbers) or leaks(*numbers))
