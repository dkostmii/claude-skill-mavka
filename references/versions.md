# Releases: what works where

Check first, because the answer changes how the program must be written:

```bash
мавка </dev/null | head -1      # Розмова Мавки 1.2.1
```

| | 1.0.3 | 1.2.1 (December 2026) |
| --- | --- | --- |
| Latin and other ASCII in texts and comments | file rejected | works |
| Latin in identifiers | no | no |
| Latin in the file name | no | works |
| `«» — ’ №` and other non-ASCII outside Дієкод | file rejected | accepted, but **corrupted in texts** (bug); harmless in comments |
| emoji | file rejected | file rejected |
| `мат` | `взяти біб мат` | global; `взяти біб мат` fails |
| `аввід` | `взяти біб аввід` | global; asynchronous, takes a callback |
| `афс`, `інет` | `взяти біб …`, both work | moved to БібМ, whose 0.0.1 release is not usable yet |
| class `Послідовність` | exists | removed; `ключі()` and `значення()` return a `Список` |
| `Число("абв")` | `недійсне` | `невизначеність`; test with `х != х` |
| loop nested directly in a loop | breaks when the outer loop has `перервати` | also breaks without it |

**Choosing.** Use 1.2.1 for everything that computes and prints. A program that needs
sockets or files needs 1.0.3 for now. Both binaries can live side by side, for example as
`~/.mavka/bin/мавка` and `~/.mavka/bin/мавка-1.0.3`.

## Code that runs on both

- No ASCII letters anywhere, including comments; no `мат`.
- Integer division without `мат`: `(а - а % б) / б` for non-negative numbers.
- One loop per дія (see the traps in SKILL.md).

## БібМ 0.0.1

БібМ is loaded through РМв1, Mavka's extension API. The `бібм` launcher does it:

```bash
MAVKA=~/.mavka/bin/мавка бібм програма.м
```

As tested on macOS x86_64 in December 2026: `взяти біб афс` succeeds, but
`афс.прочитати` rejects every call with `Задіяне "тип" має бути класом Текст або Дані`,
even when given `Текст`; the other `афс` functions are absent; `взяти біб інет` fails;
debug lines are printed to standard output. Check for a newer release before relying on it:
<https://github.com/mavka-ukr/bibm/releases>.

## Installing

Ask the user before replacing an installed interpreter, and keep the old binary.

- **`укр`**, the author's installer (<https://github.com/kohutd/ukr>): checks SHA-256 and
  the GPG signature itself. Needs `wget`, `gpg`; sets up `bash` and `fish`, not `zsh`.
- **By hand**: download the archive for the platform from <https://мавка.укр>, check
  it against its `.sha256` file, and put `програми/мавка` in `~/.mavka/bin`. For `zsh`, add
  `export PATH="$HOME/.mavka/bin:$PATH"` to `~/.zshrc`.

File names in the links are Ukrainian. If a download fails, percent-encode the path and
use the punycode host `xn--80aaf6ah.xn--j1amh`.
