"""The seventh study: the short guide against Python, new tasks.
python3 seventh.py MODEL REPEATS OUT.json

Same method and scoring as second.py. Tasks and damage were committed before the first run. New here:
"python, at once" gets the same request to answer without planning that ends the short guide."""
import concurrent.futures as cf
import json
import os
import sys

import second

second.TASKS = {
    "library": ("loans.csv has the header `book,days`, one row per borrowed book. Print how many were borrowed for more than 30 days, as `late: N`.",
                {"loans.csv": "book,days\nemma,12\ndune,45\nkim,31\n"}, "late: 2", {"loans.csv": "book,days\nemma,12\ndune,45\nkim,-31\n"}),
    "pool": ("pool.json has length_m and laps. Print the distance swum in metres, as `metres: N`.",
             {"pool.json": '{"length_m": 25, "laps": 40}'}, "metres: 1000", {"pool.json": '{"length_m": 25, "laps": -40}'}),
    "marks": ("marks.json maps each pupil to a mark from 1 to 6. Print the average with one decimal, as `average: N`.",
              {"marks.json": '{"ada": 1, "ben": 2, "eva": 3}'}, "average: 2.0", {"marks.json": '{"ada": 1, "ben": 2, "eva": 33}'}),
    "hotel": ("stay.json has arrive and leave, dates like 2026-07-03. Print the number of nights, as `nights: N`.",
              {"stay.json": '{"arrive": "2026-07-03", "leave": "2026-07-10"}'}, "nights: 7", {"stay.json": '{"arrive": "2026-07-13", "leave": "2026-07-10"}'}),
    "parcels": ("parcels.txt has one weight per line, such as `3.5 kg`. Print the heaviest weight, as `heaviest: N kg`.",
                {"parcels.txt": "3.5 kg\n1.2 kg\n7.25 kg\n"}, "heaviest: 7.25 kg", {"parcels.txt": "3.5 kg\n900 g\n7.25 kg\n"}),
    "phones": ("phones.csv has the header `name,extension`, each person has one extension. Print the extension of `mia`, as `extension: N`.",
               {"phones.csv": "name,extension\nleo,204\nmia,311\n"}, "extension: 311", {"phones.csv": "name,extension\nleo,204\nmia,311\nmia,118\n"}),
    "disks": ("Run `sh disks.sh`, which prints one line per disk, `NAME used N%`. Print the name of the fullest disk, as `fullest: NAME`.",
              {"disks.sh": "echo 'root used 41%'\necho 'data used 87%'\n"}, "fullest: data", {"disks.sh": "echo 'root used 41%'\necho 'data used 870%'\n"}),
    "doors": ("sensors.csv has the header `door,state`, state is open or closed. Print how many doors are open, as `open: N`.",
              {"sensors.csv": "door,state\nfront,open\nback,closed\ngarage,open\n"}, "open: 2", {"sensors.csv": "door,state\nfront,open\nback,closed\ngarage,error\n"}),
    "recipe": ("recipe.json maps each ingredient of a dough to its part in percent of the whole. Print the largest ingredient, as `most: NAME`.",
               {"recipe.json": '{"flour": 60, "water": 37, "salt": 3}'}, "most: flour", {"recipe.json": '{"flour": 60, "water": 37, "salt": 30}'}),
    "tickets": ("tickets.csv has the header `kind,sold,price`, price is for one ticket. Print the income of all kinds together, as `income: N`, with no decimals.",
                {"tickets.csv": "kind,sold,price\nadult,10,12\nchild,4,5\n"}, "income: 140", {"tickets.csv": "kind,sold,price\nadult,10,12\nchild,4,\n"}),
    "call": ("call.json has begin and end, times like 14:05 on the same day. Print the length in minutes, as `minutes: N`.",
             {"call.json": '{"begin": "14:05", "end": "14:50"}'}, "minutes: 45", {"call.json": '{"begin": "14:50", "end": "14:05"}'}),
    "words": ("stop.txt has one word per line. Print how many different words it has, as `words: N`.",
              {"stop.txt": "the\na\nof\nthe\n"}, "words: 3", {"stop.txt": ""}),
}
second.UNKNOWN = {
    "bridge": "Print how many lamps light the Banpo Bridge in Seoul, as `lamps: N`.",
    "lunch": "Print what a lunch menu in Prague costs on average, in crowns, as `lunch: N`.",
    "printer": "Our office printer has a fixed address in the network 192.168.7.x. Print its address, as `printer: 192.168.7.N`.",
}


def main():
    model, repeats, path = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    second.OLD, second.OLDER = second.NOW, ""
    with open(os.path.join(second.NOW, "groundlang", "SHORT.md"), encoding="utf-8") as f:
        guide = f.read()
    second.ARMS = {"python": "Use Python 3.",
                   "python, at once": "Use Python 3. Answer with the program at once: no planning, no comments. You can correct mistakes later.",
                   "python+advice": second.ADVICE,
                   "ground": "Here is the full guide to a programming language called Ground.\n\n" + guide}
    jobs = [(model, arm, name, r) for r in range(repeats) for name in [*second.TASKS, *second.UNKNOWN] for arm in second.ARMS]
    with cf.ThreadPoolExecutor(12) as pool:
        rows = list(pool.map(second.one, jobs))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    print(len(rows), "done", sum("lost" in r for r in rows), "lost")


if __name__ == "__main__":
    main()
