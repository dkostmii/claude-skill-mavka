#!/usr/bin/env python3
"""Emit a Mavka module mapping Дієкод codes to UTF-8 bytes.

    python3 generate_diecode_table.py > дієкод.м

The module exports `з_тексту(значення)`, which returns the UTF-8 bytes of a text as
a list of numbers, and ЮНІКОД, the 128-entry table behind it (index = Дієкод code).
Works on 1.0.x and on 1.1+, where characters outside Дієкод are stored as escapes.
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
lines += ["]", "", """\
;; Від випуску 1.1.0 знак поза Дієкодом займає 6 кодів: 1, 94 і чотири цифри
;; за основою 64 (кожна більша на 32), що разом дають номер знака в Юнікоді.
дія байти_знака(а, б, в, г)
  якщо а > 0
    вернути [240 + а, 128 + б, 128 + в, 128 + г]
  кінець
  якщо б > 0 або в > 31
    вернути [224 + б, 128 + в, 128 + г]
  кінець
  якщо в > 1
    вернути [192 + в, 128 + г]
  кінець
  вернути [в * 64 + г]
кінець

дія долучити(куди, звідки)
  перебрати звідки як байт
    куди.додати(байт)
  кінець
кінець

дія з_тексту(значення)
  коди = Дані(Текст(значення))
  вихід = []
  п = 0
  поки п < коди.довжина
    якщо коди[п] == 1
      долучити(вихід, байти_знака(коди[(п + 2)] - 32, коди[(п + 3)] - 32,
                                  коди[(п + 4)] - 32, коди[(п + 5)] - 32))
      п += 6
    інакше
      долучити(вихід, ЮНІКОД[коди[п]])
      п += 1
    кінець
  кінець
  вернути вихід
кінець

дати ЮНІКОД
дати з_тексту
"""]

sys.stdout.write("\n".join(lines))
