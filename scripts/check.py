#!/usr/bin/env python3
"""Find mistakes in Mavka source that the interpreter reports badly or not at all.

    python3 check.py файл.м [ще.м ...]          rules for Mavka 1.1 and newer
    python3 check.py --old файл.м               rules for Mavka 1.0.x

Errors (exit status 1): characters that break the file or silently turn into
other characters, `вернути` inside `перебрати`, a loop nested directly in a loop,
arithmetic in an index without parentheses, parentheses inside `%(...)`.

This is a line-based heuristic, not a parser. It can miss things.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "diecode_charset.json"), encoding="utf-8") as fh:
    ALLOWED = set(json.load(fh)["codepoints"]) | {10, 13}

LOOPS = ("поки", "перебрати")
OPENERS = LOOPS + ("якщо", "клас", "модуль", "спробувати")


def split_source(text):
    """Return one kind per character: к (code), т (text), п (comment)."""
    kinds, i, n = [], 0, len(text)
    while i < n:
        if text.startswith(";;", i):
            end = text.find("\n", i)
            kind = "п"
        elif text.startswith(";*", i):
            end = text.find("*;", i + 2)
            end = end + 2 if end >= 0 else n
            kind = "п"
        elif text.startswith('"""', i):
            end = text.find('"""', i + 3)
            end = end + 3 if end >= 0 else n
            kind = "т"
        elif text[i] in "\"'":
            m = re.compile(r"(?:[^%s\n])*%s?" % (text[i], text[i])).match(text, i + 1)
            end = m.end()
            kind = "т"
        else:
            end, kind = i + 1, "к"
        end = n if end < 0 else end
        kinds.extend(kind * (end - i))
        i = end
    return kinds


def character_problem(ch, kind, old):
    if ord(ch) in ALLOWED:
        return None
    if old:
        return "немає в Дієкоді: випуск 1.0 не прочитає файл"
    if ord(ch) > 0xFFFF:
        return "знак поза межами перших 65536: файл не прочитається зовсім"
    if kind == "п":
        return None
    if kind == "к":
        return "у коді поза текстами дозволено лише знаки Дієкоду"
    if ord(ch) < 128:
        return None
    return "вада 1.2.1: у тексті цей знак мовчки перетвориться на інший"


def check(text, old=False):
    """Yield (line, column, message) for every problem found."""
    kinds = split_source(text)
    out, row, col = [], 1, 1
    for ch, kind in zip(text, kinds):
        why = character_problem(ch, kind, old)
        if why:
            out.append((row, col, "%r: %s" % (ch, why)))
        row, col = (row + 1, 1) if ch == "\n" else (row, col + 1)

    code = "".join(c if k == "к" or c == "\n" else " " for c, k in zip(text, kinds))
    strings = "".join(c if k == "т" or c == "\n" else " " for c, k in zip(text, kinds))

    stack = []
    for row, line in enumerate(code.split("\n"), 1):
        words = re.findall(r"[\wʼ]+", line)
        first = words[0] if words else ""
        if "вернути" in words:
            for kind in reversed(stack):
                if kind == "дія":
                    break
                if kind == "перебрати":
                    out.append((row, 1, "`вернути` всередині `перебрати` псує накопичувач: "
                                "збережіть значення, `перервати`, вернути після циклу"))
                    break
        if first in LOOPS:
            for kind in reversed(stack):
                if kind == "дія":
                    break
                if kind in LOOPS:
                    out.append((row, 1, "цикл безпосередньо в циклі може впасти або зациклитись: "
                                "винесіть внутрішній цикл в окрему дію"))
                    break
        if first in OPENERS:
            stack.append(first)
        for m in re.finditer(r"\bдія\b[^()]*\([^()]*(?:\([^()]*\)[^()]*)*\)\s*(:?)", line):
            if not m.group(1):
                stack.append("дія")
        for _ in range(words.count("кінець")):
            if stack:
                stack.pop()
        for m in re.finditer(r"[\wʼ\])]\[[^\[\]()]*[\wʼ]\s*[-+*/%][^\[\]()]*\]", line):
            out.append((row, m.start() + 2, "обчислення в індексі треба взяти в дужки: сп[(к + 1)]"))
    for row, line in enumerate(strings.split("\n"), 1):
        for m in re.finditer(r"%\([^()]*\(", line):
            out.append((row, m.start() + 1, "всередині %(...) не можна дужок: "
                        "обчисліть значення заздалегідь"))
    return sorted(out)


def main(argv):
    old = "--old" in argv
    paths = [a for a in argv if a != "--old"]
    if not paths:
        print(__doc__)
        return 2
    bad = False
    for path in paths:
        with open(path, encoding="utf-8", newline="") as fh:
            problems = check(fh.read(), old)
        print("%s: %s" % (path, "гаразд" if not problems else "зауважень: %d" % len(problems)))
        for row, col, why in problems:
            print("  %s:%d:%d  %s" % (path, row, col, why))
        bad = bad or bool(problems)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
