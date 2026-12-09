"""Reading a number out of Arabic text, and writing one back in the digits you want."""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

from ._digits import (
    ARABIC_DECIMAL,
    ARABIC_PERCENT,
    ARABIC_THOUSANDS,
    ASCII_DIGITS,
    PERSIAN_DIGITS,
    to_ascii,
    to_arabic,
    to_digits,
)

#: A plain number: optional sign, digits with optional thousands grouping, optional fraction.
_NUMBER = re.compile(r"^[+-]?(?:\d{1,3}(?:[, \u00a0\u202f]\d{3})+|\d+)(?:\.\d+)?$")


def parse_number(text: str) -> Decimal:
    """Read the number in ``text`` as a :class:`~decimal.Decimal`.

    Digits in any of the world's systems (Arabic-Indic, Persian, Devanagari, Thai, fullwidth and
    the rest of Unicode's decimal blocks), the Arabic decimal and thousands separators, grouping
    commas, grouping spaces (including no-break spaces) and a percent sign are all accepted.
    Anything else raises ``ValueError`` rather than being half-read, because a silently wrong
    amount is worse than a refusal.
    """
    if not isinstance(text, str):
        raise TypeError("parse_number() expects a str, got %s" % type(text).__name__)
    cleaned = to_ascii(text).strip()
    if cleaned.startswith("%"):
        cleaned = cleaned[1:].strip()
    if cleaned.endswith("%"):
        cleaned = cleaned[:-1].strip()
    if not cleaned:
        raise ValueError("no number in %r" % text)
    if not _NUMBER.match(cleaned):
        raise ValueError("not a number: %r" % text)
    try:
        return Decimal(re.sub(r"[, \u00a0\u202f]", "", cleaned))
    except InvalidOperation:  # pragma: no cover - the regex already rejects these
        raise ValueError("not a number: %r" % text)


def format_number(
    value,
    style: str = "ascii",
    grouping: bool = True,
    decimal_sep: str = "",
    thousands_sep: str = "",
) -> str:
    """Write ``value`` in the digit set and separators you ask for.

    ``style`` is any name :func:`shamy_arqam.digit_systems` returns: ``"ascii"``, ``"arabic"``,
    ``"persian"``, ``"devanagari"``, ``"thai"``, ``"fullwidth"`` and the rest. With ``grouping`` the integer
    part is split into threes, the way both an English and an Arabic reader expect. A
    negative value keeps its minus sign in front.
    """
    if isinstance(value, Decimal):
        number = value
    elif isinstance(value, float):
        number = Decimal(str(value))
    else:
        number = Decimal(value)
    sign = "-" if number < 0 else ""
    text = format(abs(number), "f")
    whole, _, fraction = text.partition(".")
    if grouping:
        whole = _group(whole)
    if style == "ascii":
        out = sign + whole + (("." + fraction) if fraction else "")
        if decimal_sep or thousands_sep:
            out = out.replace(",", thousands_sep or "").replace(".", decimal_sep or ".")
        return out
    return to_digits(
        sign + whole + (("." + fraction) if fraction else ""),
        style=style,
        decimal_sep=decimal_sep or None,
        thousands_sep=thousands_sep or None,
    )


def _group(digits: str) -> str:
    if len(digits) <= 3:
        return digits
    parts = []
    while len(digits) > 3:
        parts.insert(0, digits[-3:])
        digits = digits[:-3]
    parts.insert(0, digits)
    return ",".join(parts)


def is_number(text: str) -> bool:
    """True when :func:`parse_number` would accept ``text``."""
    try:
        parse_number(text)
    except (TypeError, ValueError):
        return False
    return True
