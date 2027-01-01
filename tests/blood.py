"""Does machine code give what Python gives? Needs Blood: GROUND_BLOOD=/path/to/blood python3 tests/blood.py [COUNT] [SEED]

Random programs are translated with every part handed to Blood that can be, many programs to one library."""
import io
import os
import random
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."), os.path.dirname(os.path.abspath(__file__))]
import fuzz
from groundlang import fast, native
from groundlang.cli import Stop, prepare, report
from groundlang.start import machinery


class Pure:
    """Programs that only compute, with everything the translation knows: most of their parts must run by machine."""

    def __init__(self, seed):
        self.r, self.n, self.calls = random.Random(seed), 0, []

    def name(self):
        self.n += 1
        return f"v{self.n}"

    def e(self, t, env, d=0):
        """An expression of kind t: I, F, B, L (list of int), G (list of lists), R (list of float)."""
        r = self.r
        known = [n for n, k in env if k == t]
        if known and r.random() < (0.35 if d < 3 else 0.9):
            return r.choice(known)
        x = lambda k: self.e(k, env, d + 1)
        if d > 3:
            return {"I": str(r.randint(-9, 9)), "F": f"{r.randint(-40, 40) / 8}", "B": r.choice(["true", "false"]), "L": "[1, -2, 3]", "G": "[[1, 2], [3]]", "R": "[0.5, -1.25]"}[t]
        if t == "I":
            return r.choice([lambda: str(r.choice([0, 1, 2, 3, 7, -1, -5, 1000, 4000000000])), lambda: f"({x('I')} {r.choice('+-*')} {x('I')})", lambda: f"({x('I')} {r.choice(['//', '%'])} {x('I')})",
                             lambda: f"({x('I')} {r.choice(['//', '%'])} {r.choice([1, 2, 3, 7, -2, -3, 16])})", lambda: f"len({x(r.choice('LGR'))})", lambda: f"({x('L')})[{x('I')}]", lambda: f"({x('L')})[{r.choice([0, 1, -1])}]",
                             lambda: f"{r.choice(['max', 'min'])}({x('I')}, {x('I')})", lambda: f"{r.choice(['max', 'min', 'sum'])}({x('L')})", lambda: f"abs({x('I')})", lambda: f"(if {x('B')} then {x('I')} else {x('I')})",
                             lambda: self.over("sum", "I", env, d), lambda: self.over("count", "B", env, d), lambda: f"({x('G')})[{r.choice([0, 1, -1])}][{r.choice([0, -1])}]", lambda: self.call("I", env, d)])()
        if t == "F":
            return r.choice([lambda: f"{r.randint(-99, 99) / 8}", lambda: "0.1", lambda: f"({x('F')} {r.choice('+-*')} {x(r.choice('IF'))})", lambda: f"({x('I')} {r.choice('+-*')} {x('F')})", lambda: f"({x(r.choice('IF'))} / {x(r.choice('IF'))})",
                             lambda: f"({x('R')})[{r.choice([0, 1, -1])}]", lambda: f"abs({x('F')})", lambda: f"{r.choice(['max', 'min'])}({x('F')}, {x('F')})", lambda: f"max({x('R')})"])()
        if t == "B":
            return r.choice([lambda: f"({x('I')} {r.choice(['<', '<=', '>', '>=', '==', '!='])} {x('I')})", lambda: f"({x('F')} {r.choice(['<', '>', '=='])} {x(r.choice('IF'))})", lambda: f"({x('B')} {r.choice(['and', 'or'])} {x('B')})",
                             lambda: f"(not {x('B')})", lambda: self.over(r.choice(["any", "all"]), "B", env, d), lambda: f"({x('B')} == {x('B')})"])()
        if t == "L":
            return r.choice([lambda: f"[{', '.join(x('I') for _ in range(r.randint(1, 3)))}]", lambda: self.over("map", "I", env, d), lambda: self.over("filter", "B", env, d), lambda: f"range({r.randint(0, 5)})",
                             lambda: f"range({r.randint(-3, 3)}, {x('I')} % 6)", lambda: f"({x('L')} + {x('L')})", lambda: f"({x('G')})[{r.choice([0, -1])}]", lambda: self.call("L", env, d)])()
        if t == "G":
            return r.choice([lambda: f"[{x('L')}, {x('L')}]", lambda: self.over("map", "L", env, d)])()
        return r.choice([lambda: f"[{x('F')}, {x('F')}]", lambda: self.over("map", "F", env, d)])()

    def over(self, what, kind, env, d):
        v, seq = self.name(), self.e("L", env, d + 1)
        return f"{what}({seq}, {v} -> {self.e(kind, env + [(v, 'I')], d + 1)})"

    def call(self, t, env, d):
        fs = [f for f in self.calls if f[2] == t]
        if not fs:
            return self.e(t, env, d + 1)
        f = self.r.choice(fs)
        return f"{f[0]}({', '.join(self.e(k, env, d + 2) for k in f[1])})"

    def block(self, env, free, d, loop, result):
        r, out, env = self.r, [], list(env)
        for _ in range(r.randint(1, 4)):
            k = r.random()
            if k < 0.35:
                v, t = self.name(), r.choice("IIIFBLLGR")
                out.append(f"{r.choice(['var', 'let'])} {v} = {self.e(t, env)}")
                env.append((v, t))
                if out[-1][:3] == "var":
                    free = free + [(v, t)]
            elif k < 0.6 and free:
                v, t = r.choice(free)
                out.append(f"push({v}, {self.e(t == 'G' and 'L' or t == 'R' and 'F' or 'I', env)})" if t in "LGR" and r.random() < 0.6 else f"{v}[{r.choice([0, 1, -1])}] = {self.e(t == 'G' and 'L' or t == 'R' and 'F' or 'I', env)}" if t in "LGR" and r.random() < 0.6 else f"{v} = {self.e(t, env)}")
            elif k < 0.72 and d < 3:
                out += [f"if {self.e('B', env)}", *self.block(env, free, d + 1, loop, result), *(["else", *self.block(env, free, d + 1, loop, result)] if r.random() < 0.5 else []), "end if"]
            elif k < 0.9 and d < 3:
                v = self.name()
                if r.random() < 0.3:
                    w = self.name()
                    out += [f"for {v}, {w} in {self.e('L', env)}", *self.block(env + [(v, "I"), (w, "I")], free, d + 1, True, result), "end for"]
                elif r.random() < 0.7:
                    out += [f"for {v} in {r.choice([f'range({r.randint(0, 6)})', self.e('L', env)])}", *self.block(env + [(v, "I")], free, d + 1, True, result), "end for"]
                else:
                    out += [f"var {v} = 0", f"while {v} < {r.randint(0, 5)} and {self.e('B', env)} upto {r.choice([3, 50])}", f"{v} += 1", *self.block(env + [(v, "I")], free, d + 1, True, result), "end while"]
            elif k < 0.94 and loop:
                out.append(r.choice(["break", "continue"]))
                break
            elif result and d:
                out.append(f"return {self.e(result, env)}")
                break
        return out or [f"let {self.name()} = 1"]

    def program(self):
        r, out = self.r, []
        for i in range(r.randint(1, 3)):
            kinds, t = [r.choice("IIFBLG") for _ in range(r.randint(0, 3))], r.choice("IIFBLGR")
            ps = [(f"a{j}", k) for j, k in enumerate(kinds)]
            body = self.block(ps, [], 0, False, t) + self.block(ps, [], 0, False, t)
            out += [f"fn work{i}({', '.join(n for n, _ in ps)})", "EXAMPLE", *body, f"return {self.e(t, ps)}", f"end work{i}"]
            self.calls.append((f"work{i}", kinds, t))
        calls, self.calls = self.calls, []
        for name, kinds, t in calls:
            given = [f"{name}({', '.join(self.e(k, [], 3) for k in kinds)})" for _ in range(3)]
            out[out.index("EXAMPLE")] = f"example {given[0]} is {given[0]}"
            out += [f"show {g}" for g in given[1:]]
        return "\n".join(out) + "\n"


def run(compiled):
    """(ended well, output, error)"""
    out, err = io.StringIO(), ""
    with redirect_stdout(out), redirect_stderr(io.StringIO()):
        try:
            compiled.run()
        except Exception as e:
            err = report(compiled.explain(e))
    return out.getvalue(), err


def same(a, b):
    """The values that an error shows are the last eight; which those are may differ, as a variable of a loop that is over can be missing."""
    parts = [(out, *(err.split("\n    values here: ") + [""])[:2]) for out, err in (a, b)]
    values = [dict(v.split("=", 1) for v in p[2].split(", v") if "=" in v) for p in parts]
    return parts[0][:2] == parts[1][:2] and all(values[1].get(k, v) == v for k, v in values[0].items() if k.strip("v").isdigit())


def batch(makers, seeds, tool, room):
    """Returns (programs, parts, parts done by the machine)."""
    programs, code, pieces, refused = [], [], [], []
    native.laborious = lambda e, unit: True
    for turn, make in enumerate(makers):
        for seed in range(seeds[0] + turn * 100000, seeds[-1] + 1 + turn * 100000):
            src = make(seed).program()
            try:
                unit = prepare("command", src)
                sys.setrecursionlimit(5000)
                plain, quick = native.Compiler(unit), None
                native.Native.before = len(pieces)
                quick = native.Native(unit)
            except Stop as stop:
                refused.append(report(stop.found[0]))
                continue
            programs.append((make.__name__, seed, src, plain, quick))
            pieces += quick.pieces
            code += quick.blood
    parts = fast.Parts(tool, room, f"b{seeds[0]}", native.HEAD + "\n" + "\n".join(code) + "\n", pieces)
    parts.build(wait=True)
    bad = f"{room}/{parts.name}.no"
    if os.path.exists(bad):
        sys.exit("Blood refused this:\n" + open(bad).read()[:3000])
    library, done = fast.Library(f"{room}/{parts.name}.so"), [0, 0]
    library.base, fast.GAIN = -1, 1e9  # the machine always does it
    for name, seed, src, plain, quick in programs:
        for c in (plain, quick):
            c.load()

        def watch(n, part):
            def go(slow, *args):
                mark = []
                r = part(slow and (lambda *a: mark.append(1) or slow(*a)), *args)
                done[bool(mark) or r is None] += 1
                return r
            quick.space[f"_n{n}"] = go
        at = programs.index((name, seed, src, plain, quick))
        start = sum(len(p[4].pieces) for p in programs[:at])
        for n, p in enumerate(quick.pieces):
            watch(n, library.part(start + n, *p))
        a, b = run(plain), run(quick)
        if not same(a, b):
            print(f"{name} {seed} differs\n{src}\nPython: {a}\nBlood:  {b}\n" + "\n".join(quick.code) + "\n" + "\n".join(quick.blood))
            sys.exit(1)
    if os.environ.get("REFUSED"):
        print("\n".join(refused))
    return len(programs), len(pieces), done


if __name__ == "__main__":
    tool, _ = machinery()
    if not tool:
        sys.exit("no Blood here: set GROUND_BLOOD")
    count, seed = [*map(int, sys.argv[1:3]), *[25, 0][len(sys.argv[1:3]):]]
    makers = [globals().get(n) or getattr(fuzz, n) for n in sys.argv[3].split(",")] if len(sys.argv) > 3 else [Pure, Pure, Pure, fuzz.Gen, fuzz.Knowing, fuzz.Loops, fuzz.Grids, fuzz.Walks, fuzz.Shared]
    with tempfile.TemporaryDirectory() as room:
        programs, parts, done = batch(makers, range(seed, seed + count), tool, room)
    print(f"{programs} programs agree; {parts} parts were translated, the machine did {done[0]} calls of them and left {done[1]} to Python")
