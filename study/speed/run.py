"""How long whole programs take, from start to end: python3 run.py [HOW TO START GROUND]

Both sides are written the ordinary way and must print the same. The best of several runs counts, taken in turns.
The first run of a Ground program, which also checks and translates it, is shown on its own."""
import json
import os
import random
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
G = sys.argv[1:] or [os.path.join(os.path.dirname(os.path.dirname(HERE)), "bin", "ground")]


def data():
    r = random.Random(1)
    with open("big.csv", "w") as f:
        f.write("name,hours,when\n" + "".join(f"p{i},{r.randint(0, 80)},2026-{r.randint(1, 12):02}-{r.randint(1, 28):02}\n" for i in range(100000)))
    with open("big.json", "w") as f:
        json.dump([{"name": f"p{i}", "age": r.randint(0, 99), "city": f"c{r.randint(0, 20)}"} for i in range(60000)], f)
    with open("big.log", "w") as f:
        f.write("".join(f"GET /{i} user=u{r.randint(0, 30)} ms={r.randint(1, 900)}\n" if i % 4 else "noise\n" for i in range(60000)))


def once(cmd):
    t = time.perf_counter()
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{cmd}: {r.stderr}")
    return (time.perf_counter() - t) * 1000, r.stdout


os.chdir(HERE)
data()
FRESH = ["life", "sack", "stock", "cipher", "queue", "calc", "search", "matrix", "people", "primes", "walk", "edit", "queens", "bank", "roman", "pal", "tree", "heap", "wrap", "gcd", "cart", "robot", "rle"]
won = []
print(f"{'':7}{'Python':>9}{'Ground':>9}{'first run':>11}   (ms)")
for name in ("hello", "loop", "fib", "words", "table", "json", "sieve", "log", "text", "sort", "grid", "bubble", "maze", "orbit", "prose", "report", "collatz", "mazes", *("fresh/" + n for n in FRESH)):
    py = [sys.executable, name + ("_.py" if name == "json" else ".py")]
    os.environ["GROUND_CACHE"] = "off"
    first = min(once(G + [name + ".gnd"])[0] for _ in range(3))
    del os.environ["GROUND_CACHE"]
    once(G + [name + ".gnd"])
    a, b = [], []
    for _ in range(30 if name == "hello" else 7 if "/" in name else 12):
        a.append(once(py))
        b.append(once(G + [name + ".gnd"]))
    if a[0][1] != b[0][1]:
        sys.exit(f"{name}: different output\n{a[0][1]}\n{b[0][1]}")
    x, y = min(a)[0], min(b)[0]
    won.append(y < x)
    print(f"{name.split('/')[-1]:7}{x:9.1f}{y:9.1f}{first:11.1f}   {'Ground' if y < x else 'Python'} faster, {max(x, y) / min(x, y):.2f}x")
print(f"Ground was faster in {sum(won)} of {len(won)}")
for name in ("big.csv", "big.json", "big.log"):
    os.unlink(name)
