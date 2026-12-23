#!/usr/bin/env python3
"""Check every trap this skill describes against a real interpreter.

    python3 test_skill.py [--mavka /шлях/до/мавка]

Each probe is a small correct-looking program with the output it ought to give.
KNOWN says on which releases it really gives it; "?1.2.1" means "not every time"
(memory bugs), so such a probe is shown but never counted. When a new release fixes a bug or
brings one, the probe is reported as ЗМІНИЛОСЬ and the skill's text needs editing.
Takes a few seconds. Exit status is 1 if anything changed.
"""
import argparse
import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import grade
import mavka_run

# назва: (програма, правильний вивід, випуски, де він справді такий)
KNOWN = {
    "вернути з перебрати": (
        "дія ф()\n  перебрати [1, 2] як а\n    вернути а\n  кінець\nкінець\nх = ф()\nдрук(х)\n", "1", ()),
    "вернути з поки": (
        "дія ф()\n  поки дійсне\n    вернути 1\n  кінець\nкінець\nх = ф()\nдрук(х)\n", "1", ("1.0.3", "1.2.1")),
    "вкладені поки в дії": (
        "дія ф()\n  а = 0\n  поки а < 3\n    а += 1\n    б = 0\n    поки б < 3\n      б += 1\n"
        "      друк(а, б)\n    кінець\n  кінець\n  вернути \"готово\"\nкінець\nх = ф()\nдрук(х)\n",
        "1 1\n1 2\n1 3\n2 1\n2 2\n2 3\n3 1\n3 2\n3 3\nготово", ("1.0.3", "?1.2.1")),
    "перервати зовнішній перебрати": (
        "перебрати [1, 2, 3] як а\n  перебрати [1, 2] як б\n    друк(а, б)\n  кінець\n"
        "  якщо а == 2\n    перервати\n  кінець\nкінець\n", "1 1\n1 2\n2 1\n2 2", ()),
    "перервати поки з перебрати всередині": (
        "а = 0\nпоки а < 3\n  а += 1\n  перебрати [1, 2] як б\n    друк(а, б)\n  кінець\n"
        "  якщо а == 2\n    перервати\n  кінець\nкінець\n", "1 1\n1 2\n2 1\n2 2", ("?1.0.3", "?1.2.1")),
    "внутрішній цикл в окремій дії": (
        "дія в(а)\n  б = 0\n  поки б < 2\n    б += 1\n    друк(а, б)\n  кінець\nкінець\n"
        "а = 0\nпоки а < 3\n  а += 1\n  в(а)\n  якщо а == 2\n    перервати\n  кінець\nкінець\n",
        "1 1\n1 2\n2 1\n2 2", ("1.0.3", "1.2.1")),
    "обчислення в індексі": ("с = [5, 3]\nк = 0\nдрук(с[к + 1])\n", "3", ()),
    "обчислення в індексі в дужках": ("с = [5, 3]\nк = 0\nдрук(с[(к + 1)])\n", "3", ("1.0.3", "1.2.1")),
    "дужки у вставці": ('друк("%(Текст(7))")\n', "7", ()),
    "обчислення у вставці": ('н = 7\nдрук("%(н + 1)")\n', "8", ("1.0.3", "1.2.1")),
    "рекурсія на 1000": (
        "дія ф(н)\n  якщо н == 0\n    вернути 0\n  кінець\n  вернути 1 + ф(н - 1)\nкінець\nдрук(ф(1000))\n",
        "1000", ()),
    "зміна зовнішнього імені з дії": ("к = 0\nдія н()\n  к = к + 1\nкінець\nн()\nдрук(к)\n", "1", ()),
    "зміна вмісту списку з дії": ("к = [0]\nдія н()\n  к[0] += 1\nкінець\nн()\nдрук(к[0])\n", "1", ("1.0.3", "1.2.1")),
    "латиниця в тексті": ('друк("OK")\n', "OK", ("1.2.1",)),
    "латиниця в назві": ("abc = 5\nдрук(abc)\n", "5", ()),
    "лапки «» в тексті": ('друк("«а»")\n', "«а»", ()),
    "багаторядковий текст": ('друк("""а\nб""")\n', "а\nб", ("1.0.3", "1.2.1")),
    "вбудований мат": ("друк(мат.підлога(5 / 2))\n", "2", ("1.2.1",)),
    "біб мат": ("взяти біб мат\nдрук(мат.підлога(5 / 2))\n", "2", ("1.0.3",)),
    "біб інет": ('взяти біб інет\nдрук("є")\n', "є", ("1.0.3",)),
    "// ділення націло": ("друк(5 // 2)\n", "2", ()),
}


def version(mavka, folder):
    # "мавка.версія" відома не всім випускам; старі назвуть себе за поведінкою.
    with open(os.path.join(folder, "версія.м"), "w", encoding="utf-8") as fh:
        fh.write("друк(мавка.версія)\n")
    status, out = mavka_run.run(mavka, "версія.м", folder)
    return out if status == 0 and out[:1].isdigit() else "1.0.3"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mavka")
    mavka = mavka_run.find(ap.parse_args().mavka)
    changed = 0
    with tempfile.TemporaryDirectory() as folder:
        ver = version(mavka, folder)
        known = ver if ver in ("1.0.3", "1.2.1") else "1.2.1"
        print("Мавка %s%s" % (ver, "" if ver == known else " (порівняння з %s)" % known))

        def one(item):
            i, (name, (code, want, good)) = item
            file = "проба%d.м" % i
            with open(os.path.join(folder, file), "w", encoding="utf-8") as fh:
                fh.write(code)
            # Вади памʼяті проявляються не щоразу, тому три запуски.
            runs = [mavka_run.run(mavka, file, folder, timeout=3) for _ in range(3)]
            passed = sum(r == (0, want) for r in runs)
            expected = passed == len(runs) if "?" + known in good else known in good
            return name, passed, len(runs), expected, "?" + known in good, runs[-1]

        with ThreadPoolExecutor(4) as pool:
            for name, passed, total, expected, flaky, last in pool.map(one, enumerate(KNOWN.items())):
                works = passed == total
                state = "працює" if works else "не працює"
                if flaky:
                    state = "ненадійно (цього разу %d з %d)" % (passed, total)
                note = "" if works == expected else "  <- ЗМІНИЛОСЬ %r" % (last,)
                changed += works != expected
                print("  %-38s %s%s" % (name, state, note))
    here = os.path.dirname(os.path.abspath(__file__))
    for name, ok, why in grade.grade(mavka, os.path.join(here, "..", "приклади")):
        if not ok and not (known == "1.0.3" and name == "жсон"):
            changed += 1
            print("  приклад %s: НЕВДАЧА %s" % (name, why))
    print("Усе, як описано." if not changed else "Відмінностей від опису: %d" % changed)
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main())
