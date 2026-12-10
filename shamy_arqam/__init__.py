"""shamy-arqam: Arabic digits, Arabic separators, and numbers written out in Egyptian Arabic.

Three jobs, all of them about numbers in Arabic text:

- convert between any of the world's decimal digit systems, ASCII, Arabic-Indic (٠١٢٣),
  Eastern Arabic-Indic (۰۱۲۳), Devanagari, Thai, Tibetan, fullwidth and the rest of Unicode's 65
  decimal blocks, including the Arabic decimal separator ٫ and thousands separator ٬;
- read a number out of a line of Arabic text, refusing anything that is not cleanly a number;
- write a number back in the digits you want, or out in words.

    >>> from shamy_arqam import to_ascii, to_words
    >>> to_ascii("\u0627\u0644\u0633\u0639\u0631 \u0661\u0662\u0663\u0664\u066b\u0665 \u062c\u0646\u064a\u0647")
    'السعر 1234.5 جنيه'
    >>> to_ascii("\u0967\u0968\u0969")
    '123'
    >>> digit_style("\u0967\u0968\u0969")
    'devanagari'
    >>> to_words(1234)
    'ألف وميتين وأربعة وتلاتين'
"""

from __future__ import annotations

from ._digits import (
    ARABIC_DECIMAL,
    ARABIC_DIGITS,
    ARABIC_THOUSANDS,
    PERSIAN_DIGITS,
    STYLES,
    detect_systems,
    digit_style,
    digit_systems,
    find_digits,
    has_arabic_digits,
    has_digits,
    to_arabic,
    to_ascii,
    to_digits,
)
from ._numbers import format_number, is_number, parse_number
from ._words import to_words

__version__ = "0.2.0"

__all__ = [
    "to_ascii",
    "to_digits",
    "to_arabic",
    "digit_systems",
    "detect_systems",
    "find_digits",
    "has_digits",
    "has_arabic_digits",
    "digit_style",
    "parse_number",
    "format_number",
    "is_number",
    "to_words",
    "ARABIC_DIGITS",
    "PERSIAN_DIGITS",
    "ARABIC_DECIMAL",
    "ARABIC_THOUSANDS",
    "STYLES",
]
