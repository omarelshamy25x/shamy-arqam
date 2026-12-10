"""Tests for the world's decimal digit systems: the table, the conversion and the detection."""

import os
import subprocess
import sys
import unicodedata

import pytest

import shamy_arqam
from shamy_arqam import (
    STYLES,
    detect_systems,
    digit_style,
    digit_systems,
    find_digits,
    format_number,
    has_arabic_digits,
    has_digits,
    parse_number,
    to_ascii,
    to_digits,
)
from shamy_arqam._nd import DIGIT_BLOCKS, UNICODE_VERSION

ENV = dict(os.environ, PYTHONIOENCODING="utf-8")

NAMED = {
    "devanagari": "\u0967\u0968\u0969",
    "bengali": "\u09e7\u09e8\u09e9",
    "gurmukhi": "\u0a67\u0a68\u0a69",
    "gujarati": "\u0ae7\u0ae8\u0ae9",
    "oriya": "\u0b67\u0b68\u0b69",
    "tamil": "\u0be7\u0be8\u0be9",
    "telugu": "\u0c67\u0c68\u0c69",
    "kannada": "\u0ce7\u0ce8\u0ce9",
    "malayalam": "\u0d67\u0d68\u0d69",
    "thai": "\u0e51\u0e52\u0e53",
    "lao": "\u0ed1\u0ed2\u0ed3",
    "tibetan": "\u0f21\u0f22\u0f23",
    "myanmar": "\u1041\u1042\u1043",
    "khmer": "\u17e1\u17e2\u17e3",
    "mongolian": "\u1811\u1812\u1813",
    "fullwidth": "\uff11\uff12\uff13",
}


def _run(*args, **kwargs):
    return subprocess.run(*args, env=ENV, encoding="utf-8", errors="replace", **kwargs)


def _is_decimal_zero(cp):
    try:
        return unicodedata.decimal(chr(cp)) == 0
    except ValueError:
        return False


# --- the table -------------------------------------------------------------


def test_the_table_holds_every_decimal_block_unicode_knows():
    known = {cp for cp in range(0x110000) if _is_decimal_zero(cp)}
    in_table = {zero for _, zero in DIGIT_BLOCKS}
    missing = known - in_table
    assert not missing, "missing zero code points: %s" % sorted(missing)


def test_every_entry_really_is_ten_consecutive_decimal_digits():
    """Every row is a zero followed by nine digits, as the interpreter's own database sees it.

    A row the interpreter does not know yet is skipped rather than failed: the table is generated
    from a newer Unicode than most Pythons ship, which is the point of generating it at all. The
    version test below is what catches the other direction.
    """
    for name, zero in DIGIT_BLOCKS:
        for offset in range(10):
            try:
                found = unicodedata.decimal(chr(zero + offset))
            except ValueError:
                break  # this Python predates the block; the version test covers the other way
            assert found == offset, (name, offset)


def _version(value):
    return tuple(int(part) for part in value.split(".")[:2])


def test_the_table_is_not_older_than_the_interpreter():
    assert _version(UNICODE_VERSION) >= _version(unicodedata.unidata_version), (
        "the digit table was built from Unicode %s but this Python knows %s; regenerate it from "
        "UnicodeData.txt" % (UNICODE_VERSION, unicodedata.unidata_version)
    )


def test_the_table_has_the_blocks_the_readme_names():
    names = {name for name, _ in DIGIT_BLOCKS}
    for expected in (
        "devanagari", "bengali", "gurmukhi", "gujarati", "oriya", "tamil", "telugu", "kannada",
        "malayalam", "thai", "lao", "myanmar", "khmer", "tibetan", "mongolian", "fullwidth",
    ):
        assert expected in names


def test_the_three_arabic_family_names_are_kept():
    assert digit_style("\u0661") == "arabic"
    assert digit_style("\u06f1") == "persian"
    assert digit_style("1") == "ascii"


def test_digit_systems_lists_them_with_ascii_first():
    systems = digit_systems()
    assert systems[0] == "ascii"
    assert len(systems) == len(STYLES) >= 60
    assert systems == ["ascii"] + sorted(name for name in STYLES if name != "ascii")


def test_every_style_is_ten_digits():
    for name, digits in STYLES.items():
        assert len(digits) == 10, name
        assert len(set(digits)) == 10, name


# --- conversion ------------------------------------------------------------


@pytest.mark.parametrize("style, text", sorted(NAMED.items()))
def test_those_digits_read_as_ascii(style, text):
    assert to_ascii(text) == "123"


@pytest.mark.parametrize("style", sorted(STYLES))
def test_every_system_round_trips(style):
    written = to_digits("0123456789", style=style)
    assert to_ascii(written) == "0123456789"


@pytest.mark.parametrize("style", sorted(STYLES))
def test_every_system_is_detected(style):
    assert digit_style(STYLES[style]) == style


def test_a_number_converts_between_two_other_systems():
    devanagari = to_digits("1234", style="devanagari")
    assert to_digits(devanagari, style="thai") == "\u0e51\u0e52\u0e53\u0e54"


def test_the_arabic_family_keeps_its_own_separators():
    assert to_digits("1234.5", style="arabic") == "\u0661\u0662\u0663\u0664\u066b\u0665"


def test_the_other_scripts_keep_the_ascii_separators():
    assert to_digits("1234.5", style="devanagari") == "\u0967\u0968\u0969\u096a.\u096b"
    assert to_digits("1,234", style="thai") == "\u0e51,\u0e52\u0e53\u0e54"


def test_a_sentence_final_period_is_not_a_separator():
    assert to_digits("total 12.", style="devanagari").endswith(".")


def test_letters_survive_a_conversion():
    assert to_ascii("\u0938\u0902\u0916\u094d\u092f\u093e \u0967\u0968") == "\u0938\u0902\u0916\u094d\u092f\u093e 12"


# --- detection -------------------------------------------------------------


def test_a_single_system_is_named():
    assert digit_style("\u0e51\u0e52") == "thai"


def test_a_mixed_string_is_mixed():
    assert digit_style("\u0661 2") == "mixed"
    assert digit_style("\u0967 2") == "mixed"


def test_text_without_digits_names_nothing():
    assert digit_style("abc") == ""
    assert detect_systems("abc") == []


def test_detect_systems_lists_every_system_present():
    assert detect_systems("\u0967 2 \u0e51") == ["ascii", "devanagari", "thai"]


def test_has_digits_sees_every_system_and_has_arabic_digits_does_not():
    assert has_digits("\u0967")
    assert not has_arabic_digits("\u0967")
    assert has_arabic_digits("\u0661")


# --- numbers ---------------------------------------------------------------


@pytest.mark.parametrize("style, text", sorted(NAMED.items()))
def test_a_number_reads_in_any_system(style, text):
    assert parse_number(text) == 123


def test_a_grouped_number_reads_in_bengali():
    assert parse_number("\u09e7,\u09e8\u09e9\u09ea.\u09eb") == parse_number("1234.5")


def test_a_number_is_written_in_any_system():
    assert format_number(1234, style="fullwidth") == "\uff11,\uff12\uff13\uff14"
    assert format_number(-1234, style="devanagari", grouping=False) == "-\u0967\u0968\u0969\u096a"


def test_an_unknown_style_is_a_clear_error():
    with pytest.raises(ValueError) as caught:
        to_digits("1", style="klingon")
    assert "unknown digit style" in str(caught.value)


@pytest.mark.parametrize("alias, style", [("eastern", "persian"), ("farsi", "persian"), ("arabic-indic", "arabic")])
def test_the_old_names_still_work(alias, style):
    assert to_digits("1", style=alias) == to_digits("1", style=style)


# --- the package and the command line --------------------------------------


def test_the_new_names_are_exported():
    for name in ("to_digits", "digit_systems", "detect_systems", "has_digits", "STYLES"):
        assert name in shamy_arqam.__all__


def test_the_docstring_examples_run():
    import doctest

    failures = doctest.testmod(shamy_arqam)
    assert failures.failed == 0


def test_the_cli_lists_the_systems():
    out = _run([sys.executable, "-m", "shamy_arqam", "--systems"], capture_output=True, check=True)
    lines = out.stdout.split()
    assert lines[0] == "ascii"
    assert "devanagari" in lines


def test_the_cli_converts_to_a_named_system():
    out = _run([sys.executable, "-m", "shamy_arqam", "--to", "devanagari", "123"], capture_output=True, check=True)
    assert out.stdout.strip() == "\u0967\u0968\u0969"


def test_the_cli_detects_the_system():
    out = _run([sys.executable, "-m", "shamy_arqam", "--detect", "\u0e51\u0e52"], capture_output=True, check=True)
    assert out.stdout.strip() == "thai"


def test_the_cli_detects_a_mixed_string():
    out = _run([sys.executable, "-m", "shamy_arqam", "--detect", "\u0661 2"], capture_output=True, check=True)
    assert out.stdout.strip().startswith("mixed")


def test_the_cli_still_reads_arabic_digits_to_ascii():
    out = _run([sys.executable, "-m", "shamy_arqam", "\u0661\u0662\u0663"], capture_output=True, check=True)
    assert out.stdout.strip() == "123"


def test_the_cli_formats_in_a_named_system():
    out = _run([sys.executable, "-m", "shamy_arqam", "--format", "--to", "thai", "1234"], capture_output=True, check=True)
    assert out.stdout.strip() == "\u0e51,\u0e52\u0e53\u0e54"


def test_find_digits_says_where_each_digit_is():
    assert find_digits("\u0661\u0662 3") == [
        {"index": 0, "char": "\u0661", "system": "arabic", "value": 1},
        {"index": 1, "char": "\u0662", "system": "arabic", "value": 2},
        {"index": 3, "char": "3", "system": "ascii", "value": 3},
    ]


def test_find_digits_on_a_mixed_line_picks_out_one_run():
    text = "code \u0661\u0662\u0663 and id 456"
    arabic = [d["index"] for d in find_digits(text) if d["system"] == "arabic"]
    assert "".join(text[i] for i in arabic) == "\u0661\u0662\u0663"
    assert [d["value"] for d in find_digits(text) if d["system"] == "ascii"] == [4, 5, 6]


@pytest.mark.parametrize("style", sorted(STYLES))
def test_find_digits_reports_system_and_value_for_every_style(style):
    found = find_digits(STYLES[style])
    assert [d["system"] for d in found] == [style] * 10
    assert [d["value"] for d in found] == list(range(10))
    assert [d["index"] for d in found] == list(range(10))
    assert all(set(d) == {"index", "char", "system", "value"} for d in found)


def test_find_digits_on_text_without_digits_is_empty():
    assert find_digits("abc") == []
    assert find_digits("") == []


@pytest.mark.parametrize("value", [None, 123, ["1"]])
def test_find_digits_rejects_a_non_string(value):
    with pytest.raises(TypeError, match=r"find_digits\(\) expects a str"):
        find_digits(value)


def test_detect_systems_and_digit_style_agree_with_find_digits():
    assert detect_systems("\u0661 2") == ["arabic", "ascii"]
    assert digit_style("\u0661 2") == "mixed"
    assert digit_style("\u0e51\u0e52") == "thai"
