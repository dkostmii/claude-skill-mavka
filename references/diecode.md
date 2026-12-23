# Дієкод

Mavka does not store text as Unicode. Source files are transcoded into **Дієкод**, a
128-code character set, and `Текст` values hold Дієкод codes at runtime. The
interpreter converts back to UTF-8 when it prints, so this is invisible until you
either put an unsupported character in the source or need to produce raw bytes.

Since 1.1.0 a character outside the set is stored as an escape. 1.0.3 rejects it.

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

**Not in the set:** every Latin letter, `«` `»` `—` `’` `…` `№`, and tab (9).

## Characters outside the set (1.1.0 and newer)

Such a character takes **six** codes: `1`, `94`, then four base-64 digits of its Unicode
number, each plus 32. Latin `a` (97 = 1·64 + 33) is `1 94 32 32 33 65`.

- `"OK".довжина` is 12. Slicing, indexing and `Список(текст)` cut through the middle of a
  character. Compare whole texts with `==`, and keep a text in pieces if you must count it.
- Only ASCII survives. For any other character 1.2.1 stores just the first UTF-8 byte, so
  `"«"` prints as `Â`. In comments that is harmless. Emoji make the whole file unreadable.
- Identifiers and keywords still allow only Дієкод: `abc = 5` fails.

On 1.0.3 every such character, even in a comment, fails the file with
`Не вдалося перекодувати файл в код мавки` and no line number.

There are no escape sequences on any release. A line break or a quote goes into a
`"""..."""` text. JSON on 1.2.1 can therefore be written directly:

```
друк("""{"city": "%(місто)", "temperature": %(градуси)}""")
```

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

The module exports `з_тексту(значення)`, which returns a list of UTF-8 bytes. It handles the
escapes above and runs on both releases:

```
взяти модуль .дієкод [з_тексту]
байти = Дані(з_тексту("Львів"))
```

It also renders numbers: `з_тексту(3.14)` yields the bytes `51 46 49 52`.

### ASCII fragments on 1.0.3

The source cannot hold them, so write commented byte lists:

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
