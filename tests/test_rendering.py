import pytest
from PIL import Image, ImageChops

from captions import TEXT_150, WORD_60
from meme_generator.fitting import CaptionTooLong
from meme_generator.rendering import render_caption


def changed_box(before: Image.Image, after: Image.Image) -> tuple[int, int, int, int]:
    bbox = ImageChops.difference(before, after).getbbox()
    assert bbox is not None
    return bbox


def changed_rows(before: Image.Image, after: Image.Image) -> tuple[int, int]:
    _, top, _, bottom = changed_box(before, after)
    return top, bottom


def test_top_text_only_changes_top_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, "hello", None))
    assert top < 20
    assert bottom < source.height // 4 + 10


def test_bottom_text_only_changes_bottom_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, None, "hello"))
    assert top > source.height * 3 // 4 - 10
    assert bottom > source.height - 20


def test_render_does_not_modify_source() -> None:
    source = Image.new("RGB", (200, 100), "black")
    render_caption(source, "x", None)
    assert source.getbbox() is None or source.getextrema() == ((0, 0), (0, 0), (0, 0))


def assert_within_middle_90_percent_and_a_quarter_high(
    source: Image.Image, meme: Image.Image
) -> tuple[int, int]:
    left, top, right, bottom = changed_box(source, meme)
    width, height = source.size
    assert left >= 0.05 * width - 1
    assert right <= 0.95 * width + 1
    assert bottom - top <= height // 4
    return top, bottom


def test_long_top_text_stays_in_middle_90_percent_and_in_upper_quarter() -> None:
    """T9, AK 2 and AK 3."""
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    top, bottom = assert_within_middle_90_percent_and_a_quarter_high(
        source, render_caption(source, TEXT_150, None)
    )
    assert top < 20
    assert bottom < source.height // 2


def test_long_bottom_text_stays_in_middle_90_percent_and_in_lower_quarter() -> None:
    """T9, AK 2 and AK 3."""
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    top, bottom = assert_within_middle_90_percent_and_a_quarter_high(
        source, render_caption(source, None, TEXT_150)
    )
    assert top > source.height // 2
    assert bottom > source.height - 20


def test_long_top_text_does_not_shrink_short_bottom_text() -> None:
    """T10, A6: Top text and Bottom text are fitted independently."""
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    lower_half = (0, 200, 400, 400)
    alone = render_caption(source, None, "hi").crop(lower_half)
    together = render_caption(source, TEXT_150, "hi").crop(lower_half)
    assert changed_box(source.crop(lower_half), together) == changed_box(
        source.crop(lower_half), alone
    )


def test_bottom_text_that_does_not_fit_names_its_field() -> None:
    """T11, A9 and A10."""
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    with pytest.raises(CaptionTooLong) as raised:
        render_caption(source, "hi", WORD_60)
    assert raised.value.field == "bottom_text"
