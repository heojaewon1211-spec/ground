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
            src = Knowing(i).program()
            outcome(src, False)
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
        a, b = outcome(src, False, make is Loops), outcome(src, True, make is Loops)
        seen[a[0]] += 1
        if a != b:
            print(f"seed {i} differs\n{src}\ncompiled:  {a}\nreference: {b}")
            return 1
    print(f"{count} programs agree: {seen[0]} ran to the end, {seen[1]} stopped with an error, {seen['static']} were refused")
    return 0


if __name__ == "__main__":
    numbers = list(map(int, sys.argv[1:]))
    sys.exit(main(*numbers) or main(*(numbers + [2000, 0][len(numbers):]), Knowing) or main(*(numbers + [2000, 0][len(numbers):]), Loops) or facts(*numbers) or speed(*numbers) or leaks(*numbers))
