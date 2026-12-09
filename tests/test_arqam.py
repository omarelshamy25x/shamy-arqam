"""Tests for the digit conversion, number parsing and Egyptian Arabic words."""

import os
import subprocess
import sys
from decimal import Decimal

import pytest

import shamy_arqam
from shamy_arqam import (
    ARABIC_DECIMAL,
    ARABIC_DIGITS,
    ARABIC_THOUSANDS,
    PERSIAN_DIGITS,
    digit_style,
    format_number,
    has_arabic_digits,
    is_number,
    parse_number,
    to_arabic,
    to_ascii,
    to_words,
)

ENV = dict(os.environ, PYTHONIOENCODING="utf-8")


def _run(*args, **kwargs):
    """Run the CLI as UTF-8 in both directions, whatever the platform default is."""
    kwargs.pop("text", None)
    return subprocess.run(*args, env=ENV, encoding="utf-8", errors="replace", **kwargs)


# --- digits ----------------------------------------------------------------


def test_arabic_digits_go_to_ascii_inside_a_sentence():
    assert to_ascii("\u0627\u0644\u0633\u0639\u0631 \u0661\u0662\u0663\u0664\u066b\u0665 \u062c\u0646\u064a\u0647") == "السعر 1234.5 جنيه"


def test_persian_digits_go_to_ascii():
    assert to_ascii("\u06f1\u06f2\u06f3") == "123"


def test_the_arabic_thousands_separator_becomes_a_comma():
    assert to_ascii("\u0661\u066c\u0662\u0663\u0664") == "1,234"


def test_the_separators_can_be_dropped_instead_of_replaced():
    assert to_ascii("\u0661\u066c\u0662\u0663\u0664\u066b\u0665", decimal_sep="", thousands_sep="") == "12345"


def test_ascii_text_is_returned_unchanged():
    line = "hello, world 123"
    assert to_ascii(line) == line


def test_ascii_digits_go_to_arabic_and_back():
    arabic = to_arabic("total 1234.5")
    assert arabic == "total ١٢٣٤٫٥"
    assert to_ascii(arabic) == "total 1234.5"


def test_a_sentence_ending_period_is_not_a_decimal_separator():
    assert to_arabic("total 1234.5 EGP.") == "total ١٢٣٤٫٥ EGP."


def test_persian_output_uses_its_own_digit_set():
    assert to_arabic("123", style="persian") == "۱۲۳"


def test_an_unknown_digit_style_is_a_clear_error():
    with pytest.raises(ValueError) as caught:
        to_arabic("123", style="klingon")
    assert "unknown digit style" in str(caught.value)


def test_has_arabic_digits_sees_both_sets():
    assert has_arabic_digits("\u0661")
    assert has_arabic_digits("\u06f1")
    assert not has_arabic_digits("123 abc")


@pytest.mark.parametrize(
    "text, expected",
    [
        ("\u0661\u0662", "arabic"),
        ("\u06f1\u06f2", "persian"),
        ("12", "ascii"),
        ("\u0661 2", "mixed"),
        ("abc", ""),
    ],
)
def test_digit_style_names_what_it_finds(text, expected):
    assert digit_style(text) == expected


def test_the_digit_constants_are_the_documented_code_points():
    assert ARABIC_DIGITS == "".join(chr(0x0660 + i) for i in range(10))
    assert PERSIAN_DIGITS == "".join(chr(0x06F0 + i) for i in range(10))
    assert ARABIC_DECIMAL == "\u066b"
    assert ARABIC_THOUSANDS == "\u066c"


# --- parsing ---------------------------------------------------------------


@pytest.mark.parametrize(
    "text, expected",
    [
        ("\u0661\u0662\u0663\u0664\u066b\u0665", Decimal("1234.5")),
        ("1,234.5", Decimal("1234.5")),
        ("\u0661\u066c\u0662\u0663\u0664", Decimal("1234")),
        ("\u06f1\u06f2\u06f3", Decimal("123")),
        ("-42", Decimal("-42")),
        ("+7", Decimal("7")),
        ("\u0665\u0660\u066a", Decimal("50")),
        (" 12 ", Decimal("12")),
    ],
)
def test_a_number_is_read_out_of_the_text(text, expected):
    assert parse_number(text) == expected


@pytest.mark.parametrize("separator", [" ", "\u00a0", "\u202f"])
def test_space_grouped_numbers_round_trip(separator):
    rendered = format_number(1234567, thousands_sep=separator)
    assert parse_number(rendered) == Decimal("1234567")
    assert is_number(rendered)


def test_arabic_digits_accept_a_space_grouping():
    assert parse_number("١ ٢٣٤") == Decimal("1234")


@pytest.mark.parametrize("text", ["", "abc", "12abc", "12 apples", "12 34", "1.2.3", "1,23", "--4", "\u0661\u0662\u0663x"])
def test_text_that_is_not_a_number_is_refused(text):
    with pytest.raises(ValueError):
        parse_number(text)


def test_parsing_rejects_a_non_string():
    with pytest.raises(TypeError):
        parse_number(12)


def test_is_number_answers_without_raising():
    assert is_number("\u0661\u0662")
    assert not is_number("twelve")


# --- formatting ------------------------------------------------------------


def test_an_integer_is_grouped_in_threes():
    assert format_number(1234567) == "1,234,567"


def test_grouping_can_be_turned_off():
    assert format_number(1234567, grouping=False) == "1234567"


def test_a_negative_number_keeps_its_sign():
    assert format_number(-1234.5) == "-1,234.5"


def test_arabic_output_uses_arabic_digits_and_separators():
    assert format_number(1234.5, style="arabic") == "١٬٢٣٤٫٥"


def test_a_float_is_written_from_its_shortest_repr():
    # A float carries its own binary noise, so 0.1 + 0.2 really is 0.30000000000000004.
    # Exact amounts belong in a str or a Decimal; this test pins the honest behaviour.
    assert format_number(0.1 + 0.2) == "0.30000000000000004"
    assert format_number(Decimal("0.3")) == "0.3"


def test_a_number_read_from_arabic_writes_back_the_same():
    assert format_number(parse_number("\u0661\u0662\u0663\u0664\u066b\u0665")) == "1,234.5"


# --- words -----------------------------------------------------------------


@pytest.mark.parametrize(
    "number, expected",
    [
        (0, "صفر"),
        (1, "واحد"),
        (2, "اتنين"),
        (7, "سبعة"),
        (10, "عشرة"),
        (11, "حداشر"),
        (15, "خمستاشر"),
        (19, "تسعتاشر"),
        (20, "عشرين"),
        (21, "واحد وعشرين"),
        (99, "تسعة وتسعين"),
        (100, "مية"),
        (200, "ميتين"),
        (250, "ميتين وخمسين"),
        (900, "تسعمية"),
        (999, "تسعمية وتسعة وتسعين"),
        (1000, "ألف"),
        (2000, "ألفين"),
        (3000, "تلات آلاف"),
        (8000, "تمن آلاف"),
        (11000, "حداشر ألف"),
        (100000, "مية ألف"),
        (1000000, "مليون"),
        (2000000, "مليونين"),
        (5000000, "خمس ملايين"),
        (1000000000, "مليار"),
        (7000000000, "سبع مليارات"),
        (1234, "ألف وميتين وأربعة وتلاتين"),
        (1234567, "مليون وميتين وأربعة وتلاتين ألف وخمسمية وسبعة وستين"),
    ],
)
def test_numbers_are_written_the_way_they_are_said(number, expected):
    assert to_words(number) == expected


def test_a_fraction_is_read_digit_by_digit():
    assert to_words(3.14) == "تلاتة فاصلة واحد أربعة"


def test_a_negative_number_is_prefixed_with_salib():
    assert to_words(-7) == "سالب سبعة"


def test_a_number_typed_as_text_is_accepted():
    assert to_words("1234") == "ألف وميتين وأربعة وتلاتين"


def test_a_decimal_is_accepted():
    assert to_words(Decimal("2000")) == "ألفين"


def test_a_number_outside_the_range_is_refused_rather_than_misworded():
    with pytest.raises(ValueError):
        to_words(10 ** 15)


def test_a_boolean_is_not_a_number_here():
    with pytest.raises(TypeError):
        to_words(True)


def test_a_non_numeric_string_is_a_type_error():
    with pytest.raises(TypeError):
        to_words("twelve")


# --- the package -----------------------------------------------------------


def test_the_docstring_examples_run():
    import doctest

    failures = doctest.testmod(shamy_arqam)
    assert failures.failed == 0


def test_the_version_is_declared():
    assert shamy_arqam.__version__ == "0.2.0"


# --- command line ----------------------------------------------------------


def test_the_cli_converts_to_ascii_by_default():
    out = _run([sys.executable, "-m", "shamy_arqam", "\u0661\u0662\u0663\u0664"], capture_output=True, check=True)
    assert out.stdout.strip() == "1234"


def test_the_cli_writes_arabic_digits():
    out = _run([sys.executable, "-m", "shamy_arqam", "--to-arabic", "1234"], capture_output=True, check=True)
    assert out.stdout.strip() == "\u0661\u0662\u0663\u0664"


def test_the_cli_writes_words():
    out = _run([sys.executable, "-m", "shamy_arqam", "--words", "1234"], capture_output=True, check=True)
    assert out.stdout.strip() == "ألف وميتين وأربعة وتلاتين"


def test_the_cli_formats_a_number():
    out = _run([sys.executable, "-m", "shamy_arqam", "--format", "--to-arabic", "1234.5"], capture_output=True, check=True)
    assert out.stdout.strip() == "١٬٢٣٤٫٥"


def test_the_cli_reports_a_bad_number_without_a_traceback():
    out = _run([sys.executable, "-m", "shamy_arqam", "--parse", "abc"], capture_output=True)
    assert out.returncode == 1
    assert "error:" in out.stderr
    assert "Traceback" not in out.stderr


def test_the_cli_reads_standard_input():
    out = _run([sys.executable, "-m", "shamy_arqam"], input="\u0661\u0662\u0663\n", capture_output=True, check=True)
    assert out.stdout.strip() == "123"
