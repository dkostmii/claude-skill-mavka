#!/usr/bin/env python3
"""Emit a Mavka module mapping Дієкод codes to UTF-8 bytes.

    python3 generate_diecode_table.py > дієкод.м

The module exports ЮНІКОД: a 128-entry list where index n holds the UTF-8 bytes
of the character whose Дієкод code is n (an empty list where no character exists).
Use it to turn Mavka texts into UTF-8 for files, sockets or JSON.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = json.load(open(os.path.join(HERE, "diecode_table.json")))

lines = [
    ";; Перетворення Дієкоду (внутрішнього кодування текстів Мавки) у Юнікод (УТФ-8).",
    ";; Таблиця: код Дієкоду -> байти УТФ-8. Порожній список означає, що знака немає.",
    "",
    "ЮНІКОД = [",
]
for code in range(128):
    point = TABLE.get(str(code))
    data = list(chr(point).encode()) if point is not None else []
    note = "  ;; " + chr(point) if point is not None and point > 32 else ""
    lines.append("  [%s],%s" % (", ".join(str(b) for b in data), note))
lines += ["]", "", "дати ЮНІКОД", ""]

sys.stdout.write("\n".join(lines))
