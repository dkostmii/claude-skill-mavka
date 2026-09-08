# Дієкод

Mavka does not store text as Unicode. Source files are transcoded into **Дієкод**, a
128-code character set, and `Текст` values hold Дієкод codes at runtime. The
interpreter converts back to UTF-8 when it prints, so this is invisible until you
either put an unsupported character in the source or need to produce raw bytes.

## What the set contains

| Codes | Characters |
| --- | --- |
| 0–6 | службові (0 = недійсне, 1 = Дія/вказівка) |
| 7–15 | `%` `$` `#` `@` `\` `_` `^` `~` `=` |
| 16–25 | цифри `0`–`9` |
| 26–31 | `+` `-` `*` `/` `&` `|` |
| 32–63 | великі українські літери, у власному порядку (А Б Г Д Е З И І Й К Л М Н О П Р С Т У В Ф Х Ш Ж Ц Ч Щ Я Є Ї Ю Ь) |
| 64–95 | ті самі малі літери |
| 96–105 | `Ґ` `ґ` `Ъ` `ъ` та порожні місця |
| 106–123 | `ʼ` `,` `:` `;` `.` `?` `!` `"` `'` `` ` `` `[` `]` `(` `)` `{` `}` `<` `>` |
| 126 | пропуск (32) |
| 127 | міжряд (10) |

**Not in the set:** every Latin letter, `«` `»` `—` `’` `…` `№`, tab (9) and CR (13).

## Consequences

- A Latin letter anywhere — comment, string, identifier — kills the file with
  `Не вдалося перекодувати файл в код мавки` and no line number. Use
  `scripts/check_charset.py` to locate it.
- Escape sequences do not exist, because `\n`, `\r`, `\t` all need Latin letters.
  A `Текст` is therefore always a single line with no control characters.
- Anything that must go on the wire in ASCII — HTTP request lines and headers,
  Latin JSON keys, base64 — has to be built as numbers.

## Producing bytes

`Дані` is the raw byte type. Three facts make byte work practical:

```
Дані([72, 84, 84, 80])     ;; довільні байти зі списку чисел
Дані("Львів")              ;; байти Дієкоду, а не УТФ-8: [42, 95, 83, 71, 83]
перебрати дані як б ...    ;; читання байтів по одному
```

So a list of numbers is the escape hatch for ASCII, and a table maps Дієкод to
UTF-8 for Ukrainian text.

### Ukrainian text → UTF-8 bytes

Generate the lookup module once:

```bash
python3 scripts/generate_diecode_table.py > дієкод.м
```

It writes a module exporting `ЮНІКОД` — a 128-entry list where index *n* holds the
UTF-8 bytes of the character with Дієкод code *n*. Then:

```
взяти модуль .дієкод [ЮНІКОД]

дія з_тексту(значення)
  вихід = []
  перебрати Дані(Текст(значення)) як код
    перебрати ЮНІКОД[код] як б
      вихід.додати(б)
    кінець
  кінець
  вернути вихід
кінець
```

`Текст(значення)` first means the same дія also renders numbers, so
`з_тексту(3.14)` yields the bytes `51 46 49 52`.

### ASCII fragments

Write them as commented byte lists — the comment carries the meaning that the
source cannot:

```
;; початок рядка стану: назва протоколу, його версія і пропуск
ПРОТОКОЛ = [72, 84, 84, 80, 47, 49, 46, 49, 32]
```

Generate such lines rather than typing them:

```bash
python3 -c "print(list('HTTP/1.1 '.encode()))"
```

### Reading bytes back

Incoming `Дані` are ordinary bytes, so compare them numerically instead of
converting to `Текст`. To recognise a Ukrainian word in a request, convert the
*known* word with `з_тексту` and compare byte lists — that avoids needing a
UTF-8 → Дієкод decoder at all.
