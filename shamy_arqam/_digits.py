"""Every decimal digit system Unicode has, and the separators that go with them.

Three digit sets show up in Arabic text: ASCII ``0123456789``, the Arabic-Indic set
``٠١٢٣٤٥٦٧٨٩`` used across the Arab world, and the Eastern Arabic-Indic (Persian) set
``۰۱۲۳۴۵۶۷۸۹`` used in Iran and, in places, in the Gulf. The rest of the world has the same
idea in its own script: Devanagari ``०१२३``, Bengali, Thai, Tibetan, Myanmar, Khmer, fullwidth,
and the mathematical alphabets. All of them are one Unicode category, Nd, and all of them are
handled here, because a number that arrives in Devanagari digits is the same number.
"""

from __future__ import annotations

from ._nd import DIGIT_BLOCKS, UNICODE_VERSION

ASCII_DIGITS = "0123456789"

#: The Arabic decimal separator, U+066B, and the thousands separator, U+066C.
ARABIC_DECIMAL = "\u066b"
ARABIC_THOUSANDS = "\u066c"

#: The Arabic percent sign, U+066A, and the Arabic comma, U+060C.
ARABIC_PERCENT = "\u066a"
ARABIC_COMMA = "\u060c"

#: The block names, as :mod:`unicodedata` spells them, mapped to the short name used here. Only
#: the three Arabic-family sets and ASCII need a name that is not the block name with hyphens.
_RENAMED = {
    "arabic-indic": "arabic",
    "extended arabic-indic": "persian",
}

#: Style names a caller may pass, mapped to the style they mean. The first three are the ones the
#: library was built for; the rest are accepted so a name read off Unicode does not fail here.
_ALIASES = {
    "ascii": "ascii",
    "arabic": "arabic",
    "arabic-indic": "arabic",
    "persian": "persian",
    "eastern": "persian",
    "extended-arabic-indic": "persian",
    "farsi": "persian",
}

#: ``style name -> the ten digits``, in order, for every block Unicode has.
STYLES = {}
for _name, _zero in DIGIT_BLOCKS:
    _style = _RENAMED.get(_name, _name.replace(" ", "-"))
    STYLES[_style] = "".join(chr(_zero + _offset) for _offset in range(10))

#: The Arabic-Indic digits, in order. Code points U+0660 to U+0669.
ARABIC_DIGITS = STYLES["arabic"]

#: The Eastern Arabic-Indic (Persian) digits, in order. Code points U+06F0 to U+06F9.
PERSIAN_DIGITS = STYLES["persian"]

#: Every non-ASCII digit character mapped to the ASCII digit it is.
_TO_ASCII = {}
#: Every digit character mapped to the style it belongs to.
_STYLE_OF = {}
for _style, _digits in STYLES.items():
    for _offset, _char in enumerate(_digits):
        _TO_ASCII[_char] = ASCII_DIGITS[_offset]
        _STYLE_OF[_char] = _style

#: The separators this library knows, mapped to the ASCII one they stand for.
_SEPARATORS = {
    ARABIC_DECIMAL: ".",
    ARABIC_THOUSANDS: ",",
    ARABIC_COMMA: ",",
    ARABIC_PERCENT: "%",
}

#: The styles whose numbers are written with their own decimal and thousands separators. Every
#: other block uses the ASCII period and comma, and this library does not invent one for it.
_ARABIC_FAMILY = frozenset(("arabic", "persian"))


def digit_systems() -> list:
    """The style names this library can write, sorted, ASCII first."""
    return ["ascii"] + sorted(name for name in STYLES if name != "ascii")


def _resolve(style: str) -> str:
    name = _ALIASES.get(style, style)
    if name not in STYLES:
        raise ValueError(
            "unknown digit style %r; try one of %s" % (style, ", ".join(digit_systems()[:6]) + ", ...")
        )
    return name


def has_arabic_digits(text: str) -> bool:
    """True when ``text`` holds at least one Arabic-Indic or Persian digit."""
    return any(char in ARABIC_DIGITS or char in PERSIAN_DIGITS for char in text)


def has_digits(text: str) -> bool:
    """True when ``text`` holds at least one digit in any system, ASCII included."""
    return any(char in _TO_ASCII for char in text)


def detect_systems(text: str) -> list:
    """The digit systems ``text`` uses, sorted. Empty when it holds no digits at all."""
    return sorted({_STYLE_OF[char] for char in text if char in _STYLE_OF})


def find_digits(text: str) -> list:
    """Every digit character in ``text``, in order, with its system and its value.

    ``digit_style()`` says which systems a string uses, not where they are. In a string that mixes
    two of them, the position is the part a caller needs: to convert only the Arabic-Indic run in
    ``"code \u0661\u0662\u0663 and id 456"``, they would otherwise walk the characters themselves.

    Each entry is a dict with the character's ``index`` in the string, the ``char``, the ``system``
    it belongs to and its ``value`` as an int. Characters that are not digits are not reported, so
    text with no digits at all gives an empty list.
    """
    if not isinstance(text, str):
        raise TypeError("find_digits() expects a str, got %s" % type(text).__name__)
    return [
        {"index": index, "char": char, "system": _STYLE_OF[char], "value": int(_TO_ASCII[char])}
        for index, char in enumerate(text)
        if char in _STYLE_OF
    ]


def digit_style(text: str) -> str:
    """The digit system ``text`` uses: ``"ascii"``, ``"arabic"``, ``"persian"``, a block name.

    Text that mixes two systems returns ``"mixed"``, because naming one of them would be a guess.
    Text with no digits at all returns ``""``, because there is nothing to name.
    """
    found = {entry["system"] for entry in find_digits(text)}
    if not found:
        return ""
    if len(found) == 1:
        return found.pop()
    return "mixed"


def to_ascii(text: str, decimal_sep: str = ".", thousands_sep: str = ",") -> str:
    """Rewrite every digit in ``text`` as ASCII, in any of the world's digit systems.

    The Arabic separators become ASCII ones, or nothing at all when you pass an empty string, so a
    number can be read without its grouping. Letters and everything else are left alone, so a line
    that mixes prose and numbers converts cleanly.
    """
    out = []
    for char in text:
        mapped = _TO_ASCII.get(char)
        if mapped is not None:
            out.append(mapped)
        elif char in (ARABIC_DECIMAL, ".") and decimal_sep != ".":
            out.append(decimal_sep)
        elif char in (ARABIC_THOUSANDS, ",") and thousands_sep != ",":
            out.append(thousands_sep)
        elif char in _SEPARATORS and char not in (".", ","):
            out.append(_SEPARATORS[char])
        else:
            out.append(char)
    return "".join(out)


def to_digits(
    text: str,
    style: str = "ascii",
    decimal_sep: str = None,
    thousands_sep: str = None,
) -> str:
    """Rewrite every digit in ``text`` in the digit system ``style`` names.

    The digits are read in whatever system they arrived in, so ``to_digits`` converts from any
    system to any other. The Arabic family gets its own separators (``٫`` and ``٬``) unless you
    pass others; every other block gets the ASCII period and comma, which is what those scripts
    print.

    A period or comma that sits between two digits is treated as a number separator and rewritten
    too; one that sits anywhere else, as in a sentence ending, is left alone.
    """
    name = _resolve(style)
    digits = STYLES[name]
    if decimal_sep is None:
        decimal_sep = ARABIC_DECIMAL if name in _ARABIC_FAMILY else "."
    if thousands_sep is None:
        thousands_sep = ARABIC_THOUSANDS if name in _ARABIC_FAMILY else ","
    plain = to_ascii(text)
    out = []
    for index, char in enumerate(plain):
        if char in ASCII_DIGITS:
            out.append(digits[ASCII_DIGITS.index(char)])
            continue
        if char in (".", ",") and _between_digits(plain, index):
            out.append(decimal_sep if char == "." else thousands_sep)
            continue
        out.append(char)
    return "".join(out)


def to_arabic(
    text: str,
    style: str = "arabic",
    decimal_sep: str = ARABIC_DECIMAL,
    thousands_sep: str = ARABIC_THOUSANDS,
) -> str:
    """Rewrite every digit in ``text`` in the Arabic-Indic set, or the set ``style`` names.

    Kept because it is the call the first version of this library documented; :func:`to_digits`
    does the same job and takes any system.
    """
    return to_digits(text, style=style, decimal_sep=decimal_sep, thousands_sep=thousands_sep)


def _between_digits(text: str, index: int) -> bool:
    if index == 0 or index + 1 >= len(text):
        return False
    return text[index - 1] in ASCII_DIGITS and text[index + 1] in ASCII_DIGITS
