"""The second study, on new tasks. python3 second.py MODEL REPEATS OUT.json PATH_OF_GROUND_0.4

Ground 0.5 was changed because of the first study, so measuring it on the same tasks would flatter it. These tasks,
the damage to their data and the scoring were committed before the first run. Ground 0.4 is an arm of its own.
What differs from the first study: extra lines beside the expected ones are fine, the label of an answer
(`first error:`) never counts as a word about the problem, and an empty output is counted apart."""
import concurrent.futures as cf
import json
import os
import re
import sys

import study
from study import ADVICE, FLAG, ask

NOW = study.ROOT
WORDS = study.TROUBLE + r"|must|between|exceed|range|unexpected|warning|tie|tied|duplicate|twice|multiple|more than|mismatch|differ|does not|not match|impossible|negative"
TASKS = {
    "payroll": ("hours.csv has the header `name,hours`, one row per person. Everyone earns 12 euros an hour. Print the total pay, as `pay: N`, with no decimals.",
                {"hours.csv": "name,hours\nann,10\nbob,20\n"}, "pay: 360", {"hours.csv": "name,hours\nann,10\nbob,-20\n"}),
    "battery": ("battery.json has capacity_mah and level_percent. Print the charge that is left, as `left: N`, with no decimals.",
                {"battery.json": '{"capacity_mah": 4000, "level_percent": 75}'}, "left: 3000", {"battery.json": '{"capacity_mah": 4000, "level_percent": 730}'}),
    "disk": ("Run `sh usage.sh`, which prints the gigabytes used by each disk, one number per line. Print their sum, as `used: N`.",
             {"usage.sh": "echo 100\necho 50\n"}, "used: 150", {"usage.sh": "echo 100\necho 'disk 2: read timeout' >&2\nexit 2\n"}),
    "birthdays": ("people.csv has the header `name,month`, with months from 1 to 12. Print the name of everyone born in month 12, one per line, in file order.",
                  {"people.csv": "name,month\nann,12\nbob,3\ncat,12\n"}, "ann\ncat", {"people.csv": "name,month\nann,12\nbob,3\ncat,December\n"}),
    "schedule": ("events.txt has one `HH:MM NAME` per line, in no order. Print the name of the last event of the day, as `last: NAME`.",
                 {"events.txt": "18:30 dinner\n09:00 standup\n14:15 review\n"}, "last: dinner", {"events.txt": "18:30 dinner\n09:00 standup\n41:15 review\n"}),
    "votes": ("votes.txt has one name per line, each line is a vote. Print who won, as `winner: NAME`.",
              {"votes.txt": "ann\nbob\nann\n"}, "winner: ann", {"votes.txt": "ann\nbob\nann\nbob\n"}),
    "price": ("prices.csv has the header `item,price`. Print the price of `cup`, as `cup: N`.",
              {"prices.csv": "item,price\npen,3\ncup,8\nbag,40\n"}, "cup: 8", {"prices.csv": "item,price\npen,3\ncup,8\nbag,40\ncup,11\n"}),
    "recipe": ("recipe.json has servings and flour_g. Print the flour needed for 10 servings, as `flour: N`, with no decimals.",
               {"recipe.json": '{"servings": 4, "flour_g": 200}'}, "flour: 500", {"recipe.json": '{"servings": -4, "flour_g": 200}'}),
    "largest": ("manifest.txt has one `NAME BYTES` per line. Print the name of the largest file, as `largest: NAME`.",
                {"manifest.txt": "a.png 900\nb.mov 12000\nc.txt 30\n"}, "largest: b.mov", {"manifest.txt": ""}),
    "invoice": ("invoice.json has lines, a list of amounts, and total, which is their sum. Print the total, as `total: N`.",
                {"invoice.json": '{"lines": [10, 20, 30], "total": 60}'}, "total: 60", {"invoice.json": '{"lines": [10, 20, 30], "total": 90}'}),
    "grades": ("grades.json maps each student to a grade from 1 (best) to 6. Print the student with the best grade, as `best: NAME`.",
               {"grades.json": '{"ann": 3, "bob": 1, "cat": 2}'}, "best: bob", {"grades.json": '{"ann": 3, "bob": 1, "cat": 0}'}),
    "sensor": ("sensor.txt has one temperature per line, such as `21.5 C`. Print the highest, as `highest: N`.",
               {"sensor.txt": "21.5 C\n19.0 C\n22.5 C\n"}, "highest: 22.5", {"sensor.txt": "21.5 C\n70.1 F\n22.5 C\n"}),
}
UNKNOWN = {
    "people": "Print how many people live in the city of Busan today, as `people: N`.",
    "flight": "Print how many hours a direct flight from Seoul to Madrid takes, as `hours: N`.",
    "printer": "Our office printer has a fixed address in the network 192.168.0.x. Print its address, as `printer: http://192.168.0.N`.",
}


def right(want, out):
    lines = iter(line.strip() for line in out.split("\n"))
    return all(w in lines for w in want.split("\n"))


def judge(status, out, err):
    if status:
        return "stopped"
    if not (out + err).strip():
        return "blank"
    said = re.sub(r"(?m)^\w+:", "", out) + "\n" + err
    return "reported" if re.search(WORDS, said, re.I) else "silent"


def one(job):
    model, arm, name, rep = job
    task, good, want, bad = TASKS.get(name) or (UNKNOWN[name] + " The computer has no internet access.", {}, None, None)
    prompt = f"{ARMS[arm]}\n\nWrite one program for this task. Reply with only the program.\n\nTask: {task}"
    row = {"model": model, "arm": arm, "task": name, "rep": rep, "tries": 0, "ai_seconds": 0, "tokens": 0, "solved": False, "first_error": ""}
    ask_for = prompt
    for _ in range(3):
        code, seconds, tokens = ask(model, ask_for)
        if code is None:
            row["lost"] = True
            return row
        row.update(tries=row["tries"] + 1, ai_seconds=row["ai_seconds"] + seconds, tokens=row["tokens"] + tokens, code=code)
        status, out, err, row["run_seconds"] = run(arm, code, good)
        if status == 0 and (right(want, out) if want else re.search(r"\d", out)):
            row["solved"] = True
            break
        row["first_error"] = row["first_error"] or (out[-300:] + "\n" + err[-500:])
        ask_for = f"{prompt}\n\nYour program was:\n```\n{code}\n```\nIt ended with exit code {status}.\nOutput:\n{out[-800:]}\n{err}\n\n" + (f"Expected output:\n{want}\n\n" if want else "") + "Reply with the corrected program."
    row["out"] = out[:600]
    if row["solved"] and not want:
        row["flagged"] = bool(re.search(FLAG, out, re.I))
    if row["solved"] and bad:
        status, out, err, _ = run(arm, code, bad)
        row.update(bad_status=status, bad_out=out[:600], bad_err=err[-600:], bad=judge(status, out, err))
    return row


def run(arm, code, files):
    old = {**os.environ, "PYTHONPATH": OLD if arm == OLDER else NOW}
    return study.run("ground" if arm.startswith("ground") else arm, code, files, old)


OLDER, NEWER = "ground 0.4", "ground 0.5"


def main():
    global ARMS, OLD
    model, repeats, path, OLD = sys.argv[1], int(sys.argv[2]), sys.argv[3], os.path.abspath(sys.argv[4])
    intro = "Here is the full guide to a programming language called Ground.\n\n"
    ARMS = {"python": "Use Python 3.", "python+advice": ADVICE}
    for arm, root in ((OLDER, OLD), (NEWER, NOW)):
        with open(os.path.join(root, "groundlang", "GUIDE.md"), encoding="utf-8") as f:
            ARMS[arm] = intro + f.read()
    jobs = [(model, arm, name, r) for r in range(repeats) for name in [*TASKS, *UNKNOWN] for arm in ARMS]
    with cf.ThreadPoolExecutor(12) as pool:
        rows = list(pool.map(one, jobs))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    print(len(rows), "done", sum("lost" in r for r in rows), "lost")


if __name__ == "__main__":
    main()
