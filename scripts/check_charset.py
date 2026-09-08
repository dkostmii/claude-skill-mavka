#!/usr/bin/env python3
"""Report characters that Mavka's Дієкод encoding cannot represent.

The interpreter rejects such a file with "Не вдалося перекодувати файл в код
мавки" and no line number, so this check is the fastest way to find the cause.
Latin letters are the usual culprit — Дієкод has none.

Usage:
    python3 check_charset.py файл.м [more.м ...]

Exit status is 1 if anything is unrepresentable, 0 otherwise.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ALLOWED = set(json.load(open(os.path.join(HERE, "diecode_charset.json")))["codepoints"])
ALLOWED.add(ord("\n"))


def describe(ch):
    if "A" <= ch <= "Z" or "a" <= ch <= "z":
        return "латинська літера (Дієкод не має латиниці)"
    if ch == "\t":
        return "табуляція (використайте пропуски)"
    if ch == "\r":
        return "повернення каретки (збережіть файл із перенесеннями рядків Unix)"
    return "немає в Дієкоді"


def check(path):
    problems = []
    with open(path, encoding="utf-8") as fh:
        for row, line in enumerate(fh, 1):
            for col, ch in enumerate(line.rstrip("\n"), 1):
                if ord(ch) not in ALLOWED:
                    problems.append((row, col, ch, describe(ch)))

    if not problems:
        print("%s: гаразд" % path)
        return True

    print("%s: %d непридатних знаків" % (path, len(problems)))
    for row, col, ch, why in problems:
        print("  %s:%d:%d  %r  — %s" % (path, row, col, ch, why))
    return False


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    return 0 if all([check(p) for p in argv]) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
