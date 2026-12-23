#!/usr/bin/env python3
"""Grade a directory of Mavka solutions against приклади/завдання.json.

    python3 grade.py тека_з_розвʼязками [--mavka /шлях/до/мавка]

The directory holds one file per task, named <назва>.м. Useful for comparing how
well different language models write Mavka: give each model the "умова" of every
task, save its answers, and run this script. Exit status is 1 unless all pass.

Solutions are executed on this machine with your permissions. Read code from a
source you do not trust before grading it.
"""
import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import mavka_run

TASKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "приклади", "завдання.json")


def grade(mavka, folder):
    with open(TASKS, encoding="utf-8") as fh:
        tasks = json.load(fh)

    def one(task):
        name = task["назва"] + ".м"
        if not os.path.exists(os.path.join(folder, name)):
            return task["назва"], False, "немає файлу"
        status, out = mavka_run.run(mavka, name, folder)
        ok = status == 0 and out == "\n".join(task["вивід"])
        return task["назва"], ok, "" if ok else "вихід %s: %s" % (status, " | ".join(out.split("\n"))[:160])

    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(one, tasks))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--mavka")
    a = ap.parse_args()
    results = grade(mavka_run.find(a.mavka), a.folder)
    for name, ok, why in results:
        print("%-12s %s %s" % (name, "гаразд" if ok else "НЕВДАЧА", why))
    passed = sum(ok for _, ok, _ in results)
    print("Разом: %d з %d" % (passed, len(results)))
    sys.exit(0 if passed == len(results) else 1)
