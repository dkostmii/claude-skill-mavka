---
name: mavka
description: Write, run and debug programs in Mavka (Мавка) — the Ukrainian-language programming language whose source files end in .м and run under the `мавка` interpreter. Covers its syntax, its Дієкод character encoding (which forbids Latin letters in source), its standard library (мат, афс, аввід, інет), and a catalogue of interpreter traps whose error messages point nowhere useful. Use this skill whenever a task touches a .м file, the `мавка` CLI, `біб інет`, Дієкод, or a request to write code "мовою Мавка" / "українською мовою програмування" — including porting existing code to Mavka and diagnosing errors like "Не вдалося перекодувати файл в код мавки" or "Не вдалось розібрати на сполуки".
---

# Mavka (Мавка)

Mavka is a dynamic language written entirely in Ukrainian. Everything — keywords,
identifiers, the standard library — is Cyrillic. Version 1.0.3 is the current release.

```bash
мавка програма.м          # виконати файл
мавка                     # інтерактивна розмова (REPL)
```

The interpreter is installed at `~/.mavka/bin/мавка`. It is normally on `PATH` in
the user's interactive shell, but a non-interactive shell does not read `~/.zshrc`,
so prefix commands with `export PATH="$HOME/.mavka/bin:$PATH"` when running from a
script or tool.

## The two rules that cause most failures

**1. Source may contain only characters that exist in Дієкод.** Mavka does not
store text as Unicode; it transcodes source into its own 128-character set. That set
has Ukrainian letters, digits and common punctuation — but **no Latin letters at
all**, and no `«»`, `—`, `’`, `…`, tab or CR. A single stray Latin letter (even
inside a comment or a string) fails the whole file with:

```
Не вдалося перекодувати файл в код мавки.
```

There is no line number. Run the bundled checker before running anything:

```bash
python3 scripts/check_charset.py програма.м
```

Two consequences worth internalising: escape sequences like `\n` are impossible
(they need Latin `n`), and any protocol that requires ASCII — HTTP, JSON keys in
Latin, base64 — must be emitted as numeric byte values. See
`references/diecode.md` for the table and the recipes.

**2. The file name must not contain Latin letters.** `сортування.м` runs;
`sort.м` fails with `Неможливо виконати файл`. Digits, `_` and any extension are
fine (`тест1.м`, `тест.мавка` both work). Directory names may contain Latin.

## Syntax in one page

```
;; однорядковий коментар
;* багаторядковий
   коментар *;

число = 42                      ;; призначення
текст = "Привіт, %(число)!"     ;; вставка значень у текст
список = [1, 2, 3]
словник = { "ключ" => "значення", 10 => "десять" }

дія додати(а, б=2)              ;; параметр зі значенням за замовчуванням
  вернути а + б
кінець
додати(1, б=5)                  ;; названі задіяні йдуть після позиційних

якщо а < б
  друк("менше")
інакше якщо а == б
  друк("рівно")
інакше
  друк("більше")
кінець

поки к < 10
  к += 1
  якщо к == 5
    перестрибнути                ;; continue
  кінець
  якщо к == 8
    перервати                    ;; break
  кінець
кінець

перебрати 0..10 як ел ... кінець   ;; 0..10 без 10, 0..=10 з 10
перебрати список як ел ... кінець
перебрати список ... кінець        ;; неявна змінна називається "цей"

клас Планета
  назва = "Земля"
  маса
кінець
дія Планета.вага(м)
  вернути м * я.маса             ;; "я" — це сам предмет
кінець
земля є Планета                  ;; перевірка класу

спробувати
  впасти "халепа"
зловити п
  друк("зловив: %(п)")
кінець
```

Operators: `+ - * / %`, `== != < <= > >=`, `і`, `або`, `не`, `+=`.
Values: `дійсне` / `недійсне` (true / false and null in one).

**Модулі.** A file is a module, but only names explicitly given with `дати` are
visible to importers:

```
;; байти.м
дія позиція(сп, б) ... кінець
дати позиція
```
```
взяти модуль .байти            ;; байти.позиція(...)
взяти модуль .байти [позиція]  ;; позиція(...)
взяти біб мат                  ;; стандартна бібліотека
```

## Traps

These are the things that cost hours. The error messages rarely point at the real
cause, so recognising the shape of the mistake matters more than reading the error.

| Trap | Symptom | What to do instead |
| --- | --- | --- |
| `вернути` inside `перебрати` | the call returns nothing; caller reports `Діяча "х" не призначено` on the *next* line | assign to a variable, `перервати`, and `вернути` after the loop. `вернути` inside `поки` is fine. |
| expression inside `[]` | `Не вдалось розібрати на сполуки` on the enclosing statement | wrap it: `сп[(к + 1)]`, or compute the index into a variable first |
| `х = недійсне` | later reads say `Діяча "х" не призначено` | assigning `недійсне` *unbinds* the name. Use `""`, `[]` or `-1` as a "not found" marker |
| forgetting `дати` | imported name is silently `недійсне` | export every public name; there is no error for importing something that does not exist |
| `//` (ділення націло) | `Операція ... не підтримується` | `мат.підлога(а / б)` |
| `а + 1` where `а` is text | `Додати можна лише числа або тексти` | `+` never mixes types; use `"%(а)%(б)"` or `Число(а)` / `Текст(а)` |
| Latin letter anywhere in source | `Не вдалося перекодувати файл в код мавки` (no line) | run `scripts/check_charset.py` |
| literal newline inside `"..."` | `Не вдалось розібрати на знаки` | texts are single-line; build multi-line output from byte values or several `друк` calls |

`Не вдалось розібрати на сполуки` means "could not parse". It is reported against
the outermost statement, so when it points at a `поки` or a `дія`, the real defect
is usually somewhere in the body.

## How to work in Mavka effectively

Mavka's diagnostics are thin, and its 1.0.3 runtime has sharp edges that no amount
of reading the docs reveals. The fastest loop is empirical: before writing a
hundred-line program, confirm each unfamiliar construct in a three-line file and run
it. That habit turns a baffling `Не вдалось розібрати на сполуки` at the end into a
five-second answer in the middle.

When a program does fail, bisect rather than stare. Copy the failing дія into its
own file with a literal argument and shrink it until the error moves. Because the
parse errors name the outermost statement, deleting single lines is a poor probe —
extracting whole functions works much better.

Prefer `друк` with several arguments (`друк("місто:", назва)`) over building one
text, and `"%(значення)"` interpolation over concatenation, since `+` refuses mixed
types.

## Reference files

Read these when the task actually needs them — they are long.

- `references/diecode.md` — the Дієкод character set, why ASCII output needs byte
  lists, and worked recipes for emitting UTF-8 and ASCII bytes. Read this before
  writing anything that talks a network protocol or produces JSON.
- `references/stdlib.md` — the four library modules (`мат`, `афс`, `аввід`, `інет`)
  with signatures, plus a complete minimal HTTP server over `біб інет`.
- `references/syntax.md` — the fuller syntax reference: built-in classes and their
  methods (`Текст`, `Список`, `Словник`, `Дані`, `Число`), module forms, packages.

Official documentation: <https://мавка.укр/документація/index.html>
