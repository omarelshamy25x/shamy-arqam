# Changelog

## Unreleased

- `find_digits(text)` returns every digit in a string in order, with its index, the system it
  belongs to and its value, so a string that mixes two systems can be read one character at a
  time; `digit_style()` is now written in terms of it (#3).
- `parse_number()` reads a number grouped with ASCII spaces, no-break spaces or narrow no-break spaces when each group has three digits, so it round-trips `format_number(..., thousands_sep=...)` (#2).

## 0.2.0

- Every decimal digit block Unicode has, not only the Arabic three: 77 systems, ASCII included,
  generated from the Unicode 18.0.0 Character Database rather than from the interpreter's own
  `unicodedata`, and checked against `unicodedata` for every code point in Unicode.
- `to_digits(text, style)` converts between any two systems through the ASCII pivot, and picks
  the Arabic family's own separators (`٫` `٬`) for Arabic and Persian and the ASCII ones for
  every other block.
- `digit_systems()`, `detect_systems(text)`, `digit_style(text)` and `has_digits(text)`.
- `to_ascii()` now reads every system, and `parse_number()` and `format_number()` accept every
  system, so a Bengali or fullwidth number parses and a Thai one formats.
- Command line: `--to STYLE`, `--systems`, `--detect`; `--to-arabic` and `--to-persian` still
  work.
- The Egyptian Arabic words are unchanged and stay Arabic only, which the README now says.
- 300 tests, on Python 3.8-3.13 and Windows.

## 0.1.0

- `to_ascii` and `to_arabic` convert between the ASCII, Arabic-Indic and Eastern
  Arabic-Indic digit sets, with the Arabic decimal and thousands separators.
- `digit_style` and `has_arabic_digits` name what a line contains.
- `parse_number` reads a number out of Arabic text and returns a `Decimal`, refusing
  anything that is not cleanly a number; `is_number` answers without raising.
- `format_number` writes a number back grouped, in any of the three digit sets.
- `to_words` writes a number out in Egyptian Arabic, with the dual and plural forms above a
  thousand, and fractions read digit by digit.
- A command line for all of it.
