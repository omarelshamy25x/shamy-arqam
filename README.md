# shamy-arqam

[![PyPI version](https://img.shields.io/pypi/v/shamy-arqam.svg)](https://pypi.org/project/shamy-arqam/)
[![Python versions](https://img.shields.io/pypi/pyversions/shamy-arqam.svg)](https://pypi.org/project/shamy-arqam/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![tests](https://github.com/omarelshamy25x/shamy-arqam/actions/workflows/tests.yml/badge.svg)](https://github.com/omarelshamy25x/shamy-arqam/actions/workflows/tests.yml)
[![docs](https://img.shields.io/badge/docs-shamy%20hub-d7613c)](https://omarelshamy25x.github.io/shamy/)

Digits and numbers in any of the world's scripts, and numbers written out in Egyptian Arabic.

الأرقام بأي خط في العالم، والأرقام مكتوبة بالحروف بالعربية المصرية.

Text mixes digit systems constantly: Arabic-Indic in a Cairo invoice, Devanagari in a Hindi
form, fullwidth in a Japanese one, and ASCII in the database underneath all of them. Every
locale also has its own decimal and thousands separators. Getting those wrong turns an amount
into a different amount, or a CSV into mojibake. This library converts between all 77 decimal
digit blocks Unicode has, detects which one a string is in, and writes numbers out in Arabic
words.

```python
>>> from shamy_arqam import (
...     digit_style, find_digits, format_number, parse_number, to_arabic, to_ascii, to_digits,
...     to_words
... )
>>> to_ascii("السعر ١٢٣٤٫٥ جنيه")
'السعر 1234.5 جنيه'
>>> to_arabic("total 1234.5")
'total ١٢٣٤٫٥'
>>> parse_number("١٬٢٣٤٫٥")
Decimal('1234.5')
>>> format_number(1234567, style="arabic")
'١٬٢٣٤٬٥٦٧'
>>> to_ascii("१२३")
'123'
>>> to_digits("1234.5", style="devanagari")
'१२३४.५'
>>> digit_style("๑๒๓")
'thai'
>>> to_words(1234)
'ألف وميتين وأربعة وتلاتين'
```

Pure Python, no dependencies, no network. Python 3.8 and up.

## Install

```
pip install shamy-arqam
```

The other libraries in this family: shamy-arabic-nlp (normalization and Arabizi), shamy-huruf (spelling folding), shamy-tashkeel (vowel marks), shamy-tashih (typo repair), shamy-tarqim (punctuation), shamy-taqsim (clitics), shamy-arqam (digits and numbers), shamy-hijri (Umm al-Qura dates), shamy-waqt (relative time), shamy-jadwal (tables).

## What it does

`to_ascii(text)` rewrites the digits of any of the world's decimal systems as ASCII: Arabic-Indic
(`٠١٢٣`), Eastern Arabic-Indic (`۰۱۲۳`), Devanagari, Bengali, Thai, Tibetan, Myanmar, Khmer,
fullwidth, the mathematical alphabets, all of them. It turns the Arabic decimal separator `٫`
and thousands separator `٬` into `.` and `,`. Letters and everything else are left alone, so a
sentence that mixes prose and numbers converts in one pass. Pass `decimal_sep=""` and
`thousands_sep=""` to drop the separators instead of replacing them.

`to_digits(text, style)` goes the other way, and between any two systems: the digits are read in
whatever system they arrived in, so `to_digits` on a Devanagari number with `style="thai"` gives
Thai digits. `to_arabic(text)` is the short call for `style="arabic"`, the digits used across the
Arab world; `style="persian"` gives the Eastern Arabic-Indic digits used in Iran. A period or
comma between two digits is treated as a number separator; one anywhere else, as at the end of a
sentence, is left alone.

`digit_style(text)` says which system a string is in: `"arabic"`, `"thai"`, `"fullwidth"`, a
block name, `"mixed"` when two systems appear together, and `""` when there are no digits at all.
`detect_systems(text)` returns every system present. `digit_systems()` lists the names you can
pass as `style`, and `has_digits(text)` answers whether there are any digits at all.
`find_digits(text)` returns every digit in the string in order, with its `index`, its `char`, the
`system` it belongs to and its `value`, so a string that mixes two systems can be read one
character at a time instead of walked by the caller.

`parse_number(text)` reads one number and returns a `Decimal`. Arabic or ASCII digits,
grouping, either separator and a trailing percent sign are accepted. Anything that is not
cleanly a number raises `ValueError` instead of being half-read.

`format_number(value, style="ascii", grouping=True)` writes a number back, grouped in threes,
in the digit system you ask for, which is any name `digit_systems()` returns. `is_number(text)` answers the same question as `parse_number`
without raising.

`to_words(number)` writes a number out in Egyptian Arabic words, up to a trillion.

## Every digit system, and where the separators come from

The digit table is generated from the Unicode Character Database (Unicode 18.0.0), not typed by
hand and not read out of the interpreter, because a table taken from `unicodedata` is only as new
as the Python it runs on. That is 77 blocks, ASCII included, from Arabic-Indic and Devanagari to
Kawi, Nag Mundari and the mathematical alphabets.

Three tests keep it honest: every row must be a zero followed by nine decimal digits according to
`unicodedata`, every decimal digit code point the interpreter knows must be in the table, and the
build fails if the interpreter knows a newer Unicode than the table was generated from, so a
future Python gets a clear message instead of a silent gap.

Two rules decide the separators:

- **The Arabic family** (`arabic`, `persian`) is written with its own: `٫` for the decimal and
  `٬` for the thousands, because that is what Arabic typesetting uses.
- **Every other block** keeps the ASCII `.` and `,`, because those scripts print ASCII
  separators. This library does not invent a separator for a script that does not have one.

Command line:

```
$ shamy-arqam --systems            # the 77 names, ASCII first
$ shamy-arqam --to devanagari 1234.5
१२३४.५
$ shamy-arqam --detect "๑๒๓"
thai
$ shamy-arqam --detect "١ 2"
mixed (arabic, ascii)
$ shamy-arqam --format --to thai 1234
๑,๒๓๔
```

## The words are Egyptian, and that is on purpose

The forms are the ones people say in Cairo: `اتنين`, `مية`, `تمانين`, `حداشر`. Above a
thousand the language's own dual and plural are used, not a mechanical suffix:

| Number | Words |
| --- | --- |
| 1 000 | ألف |
| 2 000 | ألفين |
| 3 000 | تلات آلاف |
| 11 000 | حداشر ألف |
| 100 000 | مية ألف |
| 5 000 000 | خمس ملايين |

The short combining forms are used in front of a counted noun (`تلات آلاف`, `تمن ملايين`),
the way the language does. A fraction is read digit by digit after `فاصلة` (`3.14` is
`تلاتة فاصلة واحد أربعة`), which is how a decimal is read aloud. A negative number is
prefixed with `سالب`.

## What it does not do

- **The words are Arabic only.** `to_words()` writes Egyptian Arabic and nothing else. Widening
  the digits to every script did not widen the words: there is no Hindi, no Thai and no
  English number-to-words here, and there is no plan to add one.
- **It converts decimal digits, not numerals.** Roman numerals, the CJK `一二三`, the Arabic
  abjad letters, and any other counting system that is not a Unicode decimal digit block are
  out of scope.
- **It does not normalise the letters around the digits.** `۱۲۳` and `١٢٣` convert to the same
  ASCII, but the text stays as written; no Arabic letter normalisation, no Indic shaping.
- **`to_ascii` treats the Arabic comma as a thousands separator** wherever it appears, not only
  between digits, because in Arabic text it usually is one. A comma that separates two clauses
  becomes an ASCII comma, which is what you wanted anyway, but it is a rewrite, not a check.

- **It does not write Modern Standard Arabic.** `اثنان`, `مائة` and `ثمانون` are a different
  register with different agreement rules, and mixing them into one table would produce text
  that reads wrong in both. The formal table is a separate job, not a flag on this one.
- **It does not guess at malformed numbers.** `1,23` and `12abc` raise rather than being
  repaired, because a wrong amount that looks right is the expensive kind of bug.
- **It does not handle money, currencies or units.** It writes numbers, not amounts with
  names attached.
- **A `float` is written from its shortest repr**, so `0.1 + 0.2` comes out as
  `0.30000000000000004`. That is the value the float actually holds. For money, pass a `str`
  or a `Decimal`.

## Command line

```
shamy-arqam "السعر ١٢٣٤٫٥"              # digits and separators to ASCII
shamy-arqam --to-arabic 1234.5           # ... and the other way round
shamy-arqam --to-persian 1234.5          # Eastern Arabic-Indic digits
shamy-arqam --words 1234                 # Egyptian Arabic words
shamy-arqam --parse ١٬٢٣٤٫٥              # read one number
shamy-arqam --format --to-arabic 1234567 # grouped, in Arabic digits
echo "١٢٣" | shamy-arqam                 # standard input
```

## Contributing

Good first issues are labelled in the tracker. Tests are plain pytest, no network:

```
pip install -e .[test]
pytest
```

## License

MIT.
