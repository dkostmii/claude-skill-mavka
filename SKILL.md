---
name: mavka
description: Write, run and debug programs in Mavka (Мавка) — the Ukrainian-language programming language whose source files end in .м and run under the `мавка` interpreter. Covers its syntax, the Дієкод character encoding, differences between releases 1.0.3 and 1.2.1, the standard library (мат, аввід, БібМ with афс and інет), and a tested catalogue of interpreter traps, including ones that crash or loop without an error message. Use this skill whenever a task touches a .м file, the `мавка` CLI, `біб інет`, Дієкод, or a request to write code "мовою Мавка" / "українською мовою програмування" — including porting existing code to Mavka and diagnosing errors like "Не вдалося перекодувати файл в код мавки" or "Не вдалось розібрати на сполуки".
---

# Mavka (Мавка)

Mavka is a dynamic language written entirely in Ukrainian. Everything — keywords,
identifiers, the standard library — is Cyrillic. The current release is 1.2.1; many
machines still have 1.0.3, and the two differ in ways that decide how to write a program.

**First, find out which one is installed:**

```bash
мавка </dev/null | head -1      # Розмова Мавки 1.2.1
```

Rules below are for 1.2.1 unless they say otherwise. `references/versions.md` has the
comparison, installation, and what to do when a program needs files or sockets.

```bash
мавка програма.м          # виконати файл
мавка                     # інтерактивна розмова (REPL)
```

The interpreter is installed at `~/.mavka/bin/мавка`. It is normally on `PATH` in
the user's interactive shell, but a non-interactive shell does not read `~/.zshrc`,
so prefix commands with `export PATH="$HOME/.mavka/bin:$PATH"` when running from a
script or tool.

## Three rules that prevent most failures

**1. At most one loop per дія.** Put an inner loop into its own дія and call it. A loop
written directly inside another loop can crash the interpreter, restart the program or
never end, because of a memory bug. It may also work by luck, so a passing run proves
nothing. In our tests every program with the inner loop moved out worked on both releases.

**2. Never write `вернути` inside `перебрати`.** Store the value, `перервати`, and return it
after the loop. `вернути` inside `поки` is fine.

**3. Watch the characters.** Identifiers may use only Ukrainian letters, digits and `_`.
Latin is allowed in texts, comments and file names (1.0.3: nowhere). In texts avoid
characters outside both ASCII and Дієкод, such as `«» — № €`: 1.2.1 silently turns them into
others. Emoji anywhere make the file unreadable. There are no escape sequences: for a line
break or a quote inside a text use `"""..."""`. No tabs in code.

Run the bundled checker before running a program. It looks for all three:

```bash
python3 scripts/check.py програма.м          # --old for 1.0.3
```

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
Values: `дійсне` / `недійсне` (true / false and null in one). Zero and `""` are truthy.
Conditional value: `х = 5 якщо умова інакше 6`.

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
друк(мат.кор2(16))             ;; мат і аввід уже доступні; у 1.0.3: взяти біб мат
```

## Traps

These are the things that cost hours. The error messages rarely point at the real
cause, so recognising the shape of the mistake matters more than reading the error.

| Trap | Symptom | What to do instead |
| --- | --- | --- |
| `вернути` inside `перебрати` | `Діяча "х" не призначено` where the result is assigned, or `Неможливо здійснити …` | assign, `перервати`, `вернути` after the loop |
| loop directly inside a loop | crash with no message, endless output, or `Накопичувач значень заповнено!` | inner loop in its own дія |
| arithmetic inside `[]` | `Не вдалось розібрати на сполуки` | `сп[(к + 1)]` |
| parentheses inside `%(...)` | `Не вдалось розібрати на сполуки` | compute into a name first; `%(н + 1)` and `%(сп[0])` are fine |
| `к = к + 1` in a дія where `к` is outer | no error, the outer `к` stays the same | return the new value, or change the contents of a list or dictionary: `стан["к"] += 1` |
| recursion deeper than about 300 calls | `Накопичувач значень заповнено!` | a loop with your own list as a stack |
| reserved word as a name (`більше`, `менше`, `рівно`, `як`, `структура`, `чекати`, `передати`, `власна`, `тривала`, `модуль`) | `Не вдалось розібрати на сполуки` | choose another name |
| forgetting `дати` | the imported name is silently `недійсне` | export every public name |
| `//` | the operation is not supported | `мат.підлога(а / б)` |
| text `+` number | `Додати до тексту можна лише текст` | `"%(а)%(б)"`, `Число(а)` or `Текст(а)` |
| `текст[0]` | a number, not a character | `текст.зріз(0, 1)` |
| `довжина` of a text with Latin | counts 6 for each Latin letter (1.2.1) | see `references/diecode.md` |
| `взяти біб мат` on 1.2.1 | `Не вдалось взяти біб.` | delete the line, `мат` is global |

`Не вдалось розібрати на сполуки` means "could not parse". It is reported against
the outermost statement, so when it points at a `поки` or a `дія`, the real defect
is usually somewhere in the body.

## How to work in Mavka effectively

Mavka's diagnostics are thin, and its runtime has sharp edges that no amount of
reading the docs reveals. The fastest loop is empirical: before writing a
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

- `references/versions.md` — 1.0.3 against 1.2.1, code that runs on both, БібМ, installing.
- `references/diecode.md` — the character set, how other characters are stored, and how to
  get UTF-8 bytes. Read it before slicing text with Latin in it or producing raw bytes.
- `references/stdlib.md` — `мат`, `аввід`, `афс`, `інет`, and a minimal HTTP server (1.0.3).
- `references/syntax.md` — built-in classes and their methods, modules, packages.
- `приклади/` — ten tested programs that follow every rule above. Good starting points.
- `docs/вади.md` — known interpreter bugs with minimal programs, for reporting upstream.

`python3 scripts/test_skill.py` checks these claims against the installed interpreter. Run it
when the release is newer than 1.2.1, since some traps may be gone.

Official documentation: <https://мавка.укр/документація/index.html>
