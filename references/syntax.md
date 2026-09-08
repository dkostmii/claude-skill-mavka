# Syntax reference

Complements the cheat sheet in SKILL.md. Official docs:
<https://мавка.укр/документація/index.html>

## Built-in classes

### Число
Doubles. `Число("123")` parses; `Текст(200)` renders `200` (no trailing `.0`).
Constants: `нескінченність`, `невизначеність`.

### Текст
Holds Дієкод codes (see `diecode.md`). Properties and methods:
`довжина`, `зріз(від, до)` (end exclusive), `чародія_число()`, `чародія_текст()`,
iteration. There is **no** split, no find, no case conversion, no trim — write them,
or work on `Дані` byte lists instead.

Interpolation is the practical way to compose text: `"місто %(назва): %(т) °"`.
`+` joins only text with text and number with number.

### Список
`довжина` · `додати(значення)` · `забрати()` · `позиція(значення)` ·
`знайти(дія)` · `знайти_позицію(дія)` · `відібрати(дія)` · `перетворити(дія)` ·
`обернути()` · `містить(значення)` · `зріз(від, до)`

`Список(текст)` splits a text into characters; `Список(інший)` clones.
Indexing reads and writes: `сп[0] = 5`. **An index must be a plain value** —
`сп[к + 1]` fails to parse, `сп[(к + 1)]` works.

### Словник
`{ "ключ" => значення, 40 => "сорок" }`, `довжина`, `ключі()`, `значення()`,
`містить(ключ)`, `сл["ключ"] = ...`. Iterating a `Словник` directly yields keys.

### Дані
Raw bytes. `Дані(список_чисел)`, `Дані(текст)` (Дієкод bytes!), `Дані(інші)`,
`Дані.виділити(розмір)`, `Дані.обнулено(розмір)`, `довжина`, indexing, iteration.

### Дія, Клас, Модуль, Помилка, Послідовність
`дія(а, б): а + б` is the short form. A trailing `вернути` is implicit: the last
expression of a дія is its result.

## Classes

```
клас Планета
  назва = "Земля"     ;; значення за замовчуванням
  маса
кінець

дія Планета.г()
  вернути 6.6743е-11 * (я.маса / (я.радіус * я.радіус))
кінець

земля = Планета(назва="Земля", маса=5.972е24)
друк(земля є Планета)
```

`я` is the receiver. Methods may be attached after the class is defined. Exponent
notation uses `е`: `5.972е24`.

## Loops

```
перебрати 0..10 як ел     ;; 10 не входить
перебрати 0..=10 як ел    ;; 10 входить
перебрати список          ;; неявна змінна "цей"
```

`перебрати` desugars to an iterator protocol (`чародія_перебір`, `.далі()`,
`.значення`) and **loses the value of `вернути` used inside it** — assign and
`перервати` instead. `поки` has no such problem.

## Modules and packages

```
модуль якийсь            ;; вбудований модуль
  предмет = 2.10
  дати предмет
кінець
```

A file is a module of the same shape: only names listed with `дати` are exported.

```
взяти модуль привіт                    ;; з теки модулів
взяти модуль .привіт                   ;; відносний шлях
взяти модуль .тека.привіт
взяти модуль привіт як інший
взяти модуль привіт [привіт]
взяти модуль привіт [привіт як інший]
взяти біб мат
взяти пак назва                        ;; з теки "паки"
```

## Exceptions

```
спробувати
  впасти "відмова двигуна!"
зловити п
  друк("ой: %(п)")
кінець
```

## Truthiness

`дійсне` and `недійсне` are the only two boolean values, and `недійсне` doubles as
null. Zero and the empty text are **truthy**. Assigning `недійсне` to a name
removes the binding, so it cannot be used as a sentinel value.
