"""The tasks of the tenth study, written in Blood. python3 blood.py MODEL REPEATS OUT.json FOLDER_OF_BLOOD SKILL.md

Blood 0.0.29 of 2026-12-31, https://github.com/anomalyco/blood. The AI gets Blood's own guide for AI, `skills/blood/SKILL.md`."""
import concurrent.futures as cf
import json
import os
import subprocess
import sys
import tempfile
import time

import second
import tenth


def run(arm, code, files):
    with tempfile.TemporaryDirectory() as d:
        for name, body in {**files, "main.blood": code}.items():
            if body is not None:
                with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                    f.write(body)
        start = time.perf_counter()
        try:
            p = subprocess.run([os.path.join(FOLDER, "blood"), "run", "main.blood"], cwd=d, capture_output=True, text=True, timeout=40, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            return 124, "", "timed out", 40
        return p.returncode, p.stdout.strip(), p.stderr.strip()[-1500:], time.perf_counter() - start


if __name__ == "__main__":
    model, repeats, path, FOLDER, skill = sys.argv[1], int(sys.argv[2]), *sys.argv[3:6]
    with open(skill, encoding="utf-8") as f:
        guide = f.read()
    second.TASKS, second.UNKNOWN, second.run, second.OLD, second.OLDER = tenth.TASKS, tenth.UNKNOWN, run, second.NOW, ""
    second.ARMS = {"blood": "Here is the official guide to a programming language called Blood.\n\n" + guide
                   + "\n\nThe program is one file, run with `blood run main.blood` in the folder that holds the files of the task."}
    jobs = [(model, "blood", name, r) for r in range(repeats) for name in [*second.TASKS, *second.UNKNOWN]]
    with cf.ThreadPoolExecutor(10) as pool:
        rows = list(pool.map(second.one, jobs))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
