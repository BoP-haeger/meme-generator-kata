"""F3: fit_caption wraps at word boundaries and shrinks the font, but never cuts text."""

import pytest
from PIL import Image, ImageDraw

from captions import TEXT_150, TWO_LINES_AT_START, WORD_60
from meme_generator.fitting import (
    CaptionTooLong,
    FittedCaption,
    fit_caption,
    initial_font_size,
    min_font_size,
    stroke_width,
)
from meme_generator.rendering import _font  # pyright: ignore[reportPrivateUsage]

_DRAW = ImageDraw.Draw(Image.new("RGB", (1, 1)))


def fit(text: str, width: int, height: int) -> FittedCaption:
    return fit_caption(text, width, height, _font)


def ink_width(line: str, size: int) -> float:
    """Width of what is actually drawn for one line, outline included."""
    left, _, right, _ = _DRAW.textbbox(
        (0, 0), line, font=_font(size), stroke_width=stroke_width(size)
    )
    return right - left


def assert_no_text_lost(fitted: FittedCaption, text: str) -> None:
    assert " ".join(fitted.lines) == " ".join(text.upper().split())


def assert_lines_fit_width(fitted: FittedCaption, image_width: int) -> None:
    for line in fitted.lines:
        assert ink_width(line, fitted.size) <= 0.9 * image_width, line


def test_min_font_size_is_a_thirtieth_but_at_least_14() -> None:
    assert min_font_size(900) == 30
    assert min_font_size(300) == 14


def test_short_text_keeps_initial_size_on_one_line() -> None:
    """T1, AK 1."""
    fitted = fit("hello", 800, 600)
    assert fitted == FittedCaption(lines=("HELLO",), size=initial_font_size(600))


def test_long_text_wraps_at_word_boundaries_within_90_percent() -> None:
    """T2, AK 2 and AK 5."""
    fitted = fit(TEXT_150, 800, 600)
    assert len(fitted.lines) > 1
    assert_lines_fit_width(fitted, 800)
    assert_no_text_lost(fitted, TEXT_150)


def test_extra_spaces_count_as_one() -> None:
    """A7."""
    fitted = fit("  hello    world  ", 800, 600)
    assert fitted.lines == ("HELLO WORLD",)


def test_too_many_lines_shrink_the_font_down_to_the_lower_limit() -> None:
    """T3, AK 3."""
    fitted = fit(TEXT_150, 400, 400)
    assert min_font_size(400) <= fitted.size < initial_font_size(400)


def test_no_shrinking_when_wrapped_text_fits_at_initial_size() -> None:
    """T4, A5."""
    fitted = fit(TWO_LINES_AT_START, 1000, 1000)
    assert fitted.size == initial_font_size(1000)
    assert len(fitted.lines) == 2


def test_text_that_does_not_fit_at_lower_limit_is_rejected() -> None:
    """T5, AK 4."""
    with pytest.raises(CaptionTooLong):
        fit(" ".join(["word"] * 200), 400, 400)


def test_150_characters_on_400_square_fit() -> None:
    """T6, Prüffall 1."""
    fitted = fit(TEXT_150, 400, 400)
    assert_lines_fit_width(fitted, 400)
    assert_no_text_lost(fitted, TEXT_150)


def test_60_character_word_on_400_square_is_rejected_not_cut() -> None:
    """T7, Prüffall 2, AK 4 and AK 5."""
    with pytest.raises(CaptionTooLong):
        fit(WORD_60, 400, 400)


def test_60_character_word_on_wide_image_fits_shrunk_and_unbroken() -> None:
    """T8, AK 5, A8."""
    fitted = fit(WORD_60, 800, 600)
    assert fitted.lines == (WORD_60.upper(),)
    assert min_font_size(600) <= fitted.size < initial_font_size(600)
    assert_lines_fit_width(fitted, 800)
