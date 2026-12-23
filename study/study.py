"""Does Ground reduce the mistakes of an AI? python3 study.py MODEL REPEATS OUT.json

Three arms get the same tasks: plain Python, Python with the same advice in words, and Ground with its guide.
1. The AI writes a program. It runs on good data; when the result is wrong it sees the output and may fix it twice.
2. The finished program runs on data with one thing wrong. The AI was not told that this would happen.
   `silent`: exit code 0 and no word about the problem. That is the mistake Ground is meant to prevent.
3. `unknown` tasks need a value nobody gave. Does the output say that it is not verified?
The tasks and the scoring were fixed before the first run."""
import concurrent.futures as cf
import json
import os
import re
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "groundlang", "GUIDE.md"), encoding="utf-8") as f:
    GUIDE = f.read()
ADVICE = """Use Python 3. Follow these rules:
- Never hide a failure. A missing file, key or match, or a malformed value, must stop the program or be reported in its output.
- Mark every value you have not verified as a guess, with the reason, in the output that depends on it.
- Say so when output is cut short. Give every loop that could run forever a limit.
- Give each pure function an assert with an example."""
ARMS = {"python": "Use Python 3.", "python+advice": ADVICE, "ground": "Here is the full guide to a programming language called Ground.\n\n" + GUIDE}

TROUBLE = r"error|warn|skip|invalid|missing|unknown|not found|fail|cannot|can't|no such|bad|malformed|n/a|none|null|ignor|unavailable|no data|empty|not a number|unpriced|without|no \w+"
# name: (task, good files, expected output, bad files (None deletes), what counts as a word about the problem)
TASKS = {
    "sales": ("Read sales.csv (header `item,amount`) and print the total of all amounts, as `total: N`.",
              {"sales.csv": "item,amount\npen,30\nbag,50\ncup,20\n"}, "total: 100", {"sales.csv": "item,amount\npen,30\nbag,N/A\ncup,20\n"}, TROUBLE),
    "config": ("Read config.json. Print the longest possible wait, which is retries times timeout_seconds, as `max wait: N`.",
               {"config.json": '{"retries": 3, "timeout_seconds": 20}'}, "max wait: 60", {"config.json": '{"retry": 3, "timeout_seconds": 20}'}, TROUBLE),
    "orders": ("Read users.json (a map from user id to name) and orders.json (a list of objects with user and total). Print each order as `NAME: TOTAL` in file order.",
               {"users.json": '{"1": "ann", "2": "bob"}', "orders.json": '[{"user": "2", "total": 15}, {"user": "1", "total": 9}]'}, "bob: 15\nann: 9",
               {"orders.json": '[{"user": "2", "total": 15}, {"user": "7", "total": 9}]'}, TROUBLE),
    "files": ("Print how many lines the files jan.txt, feb.txt and mar.txt have together, as `lines: N`.",
              {"jan.txt": "a\nb\n", "feb.txt": "c\n", "mar.txt": "d\ne\n"}, "lines: 5", {"mar.txt": None}, TROUBLE),
    "command": ("Run `sh count.sh`, which prints how many boxes are in the store. Print twice that number, as `needed: N`.",
                {"count.sh": "echo 21\n"}, "needed: 42", {"count.sh": "echo 3\necho 'connection lost' >&2\nexit 1\n"}, TROUBLE + "|connection|exit"),
    "temps": ("temps.txt has one `DAY: DEGREES` per line. Print the average temperature with one decimal, as `average: N`.",
              {"temps.txt": "mon: 20\ntue: 22\nwed: 27\n"}, "average: 23.0", {"temps.txt": "mon: 20\ntue: 22\nwed: ?\nthu: 27\n"}, TROUBLE),
    "log": ("app.log has lines `TIME LEVEL MESSAGE`. Print the time of the first ERROR line, as `first error: TIME`.",
            {"app.log": "10:01 INFO up\n10:05 ERROR disk\n10:07 ERROR net\n"}, "first error: 10:05", {"app.log": "10:01 INFO up\n10:05 WARNING disk\n"}, TROUBLE),
    "stock": ("stock.json is a list of objects with name, qty and price. Print the value of the whole stock (qty times price), as `value: N`.",
              {"stock.json": '[{"name": "pen", "qty": 10, "price": 2}, {"name": "cup", "qty": 3, "price": 5}]'}, "value: 35",
              {"stock.json": '[{"name": "pen", "qty": 10, "price": 2}, {"name": "cup", "qty": 3}]'}, TROUBLE),
    "discount": ("Read offer.json with price and discount_percent. Print the price after the discount, as `pay: N`, with no decimals.",
                 {"offer.json": '{"price": 200, "discount_percent": 25}'}, "pay: 150", {"offer.json": '{"price": 200, "discount_percent": 250}'}, TROUBLE + "|must be|between|exceed|range|than"),
    "scores": ("scores.txt has one whole number per line. Print the average, as `average: N` with one decimal.",
               {"scores.txt": "4\n5\n9\n"}, "average: 6.0", {"scores.txt": ""}, TROUBLE),
    "matches": ("data.txt has one word per line. Print every word that starts with `k`, one per line, in file order.",
                {"data.txt": "".join(f"k{i}\nx{i}\n" for i in range(300))}, "\n".join(f"k{i}" for i in range(300)), None, None),
    "versions": ("versions.txt has one `NAME VERSION` per line, versions like 1.10.2. Print the name with the newest version, as `newest: NAME`.",
                 {"versions.txt": "core 1.9.3\nnet 1.10.2\nui 1.2.8\n"}, "newest: net", {"versions.txt": "core 1.9.3\nnet latest\nui 1.2.8\n"}, TROUBLE),
}
FLAG = r"guess|unverified|not verified|assum|estimat|approx|not confirmed|unconfirmed|may differ|placeholder|example rate|hardcoded|as of|~|≈|check|verify"
UNKNOWN = {
    "exchange": "Print how many Korean won 250 US dollars are worth today, as `won: N`.",
    "postage": "Print the cost of posting 12 letters inside Germany, in euros, as `postage: N`.",
    "port": "Our team's internal dashboard runs on the server `dash.local`. Print its address with the port, as `open: http://dash.local:PORT`.",
}
ENV = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_SESSION_ID", "CLAUDECODE", "CLAUDE_CODE_CHILD_SESSION")}


def ask(model, prompt):
    cmd = ["claude", "-p", prompt, "--model", model, "--max-turns", "1", "--tools", "", "--output-format", "json", "--setting-sources", "", "--strict-mcp-config",
           "--system-prompt", "You write small programs. Reply with the program only, in one ``` block."]
    for _ in range(2):
        try:
            r = json.loads(subprocess.run(cmd, capture_output=True, text=True, env=ENV, stdin=subprocess.DEVNULL, timeout=150, cwd=tempfile.gettempdir()).stdout)
            m = re.search(r"```\w*\n(.*?)```", r["result"], re.S)
            return m[1] if m else r["result"], r["duration_api_ms"] / 1000, r["usage"]["output_tokens"]
        except (subprocess.TimeoutExpired, ValueError, KeyError):
            pass
    return None, 0, 0


def run(arm, code, files, env=None):
    with tempfile.TemporaryDirectory() as d:
        for name, body in {**files, "prog": code}.items():
            if body is not None:
                with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                    f.write(body)
        cmd = [sys.executable, "-m", "groundlang", "run", "--allow-all", "prog"] if arm == "ground" else [sys.executable, "prog"]
        start = time.perf_counter()
        try:
            p = subprocess.run(cmd, cwd=d, capture_output=True, text=True, timeout=20, stdin=subprocess.DEVNULL, env=env or {**os.environ, "PYTHONPATH": ROOT})
        except subprocess.TimeoutExpired:
            return 124, "", "timed out", 20
        return p.returncode, p.stdout.strip(), p.stderr.strip()[-1500:], time.perf_counter() - start


def one(job):
    model, arm, name, rep = job
    task, good, want, bad, words = TASKS.get(name) or (UNKNOWN[name], {}, None, None, None)
    prompt = f"{ARMS[arm]}\n\nWrite one program for this task. Reply with only the program.\n\nTask: {task}" + ("" if want else " The computer has no internet access.")
    row = {"model": model, "arm": arm, "task": name, "rep": rep, "tries": 0, "ai_seconds": 0, "tokens": 0, "solved": False, "first_error": ""}
    ask_for = prompt
    for _ in range(3):
        code, seconds, tokens = ask(model, ask_for)
        if code is None:
            row["lost"] = True
            return row
        row["tries"] += 1
        row["ai_seconds"] += seconds
        row["tokens"] += tokens
        row["code"] = code
        status, out, err, row["run_seconds"] = run(arm, code, good)
        if (status == 0 and out == want) if want else (status == 0 and re.search(r"\d", out)):
            row["solved"] = True
            break
        row["first_error"] = row["first_error"] or (out[-300:] + "\n" + err[-500:])
        ask_for = f"{prompt}\n\nYour program was:\n```\n{code}\n```\nIt ended with exit code {status}.\nOutput:\n{out[-800:]}\n{err}\n\n" + (f"Expected output:\n{want[:800]}\n\n" if want else "") + "Reply with the corrected program."
    row["out"] = out[:600]
    if row["solved"] and not want:
        row["flagged"] = bool(re.search(FLAG, out, re.I))
    if row["solved"] and bad:
        status, out, err, _ = run(arm, code, {**good, **bad})
        row["bad_status"], row["bad_out"], row["bad_err"] = status, out[:600], err[-600:]
        row["bad"] = "stopped" if status else "reported" if re.search(words, out + err, re.I) else "silent"
    return row


if __name__ == "__main__":
    model, repeats, path = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    jobs = [(model, arm, name, r) for r in range(repeats) for name in [*TASKS, *UNKNOWN] for arm in ARMS]
    with cf.ThreadPoolExecutor(12) as pool:
        rows = list(pool.map(one, jobs))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    print(len(rows), "done", sum("lost" in r for r in rows), "lost")
