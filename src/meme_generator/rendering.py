"""Rendering: draw the Caption on one frame."""

from functools import cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from meme_generator.fitting import (
    LINE_SPACING,
    CaptionTooLong,
    FittedCaption,
    fit_caption,
    initial_font_size,
    stroke_width,
)

FONT_PATH = Path(__file__).resolve().parents[2] / "assets" / "fonts" / "Anton-Regular.ttf"
FILL = "white"
OUTLINE = "black"


@cache
def _font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_PATH, size)


def load_font() -> None:
    """Fail at startup, not on the first request, if the font is missing."""
    _font(initial_font_size(1000))


def _fit(text: str | None, field: str, width: int, height: int) -> FittedCaption | None:
    if not text or not text.strip():
        return None
    try:
        return fit_caption(text, width, height, _font)
    except CaptionTooLong as error:
        raise CaptionTooLong(field) from error


def render_caption(
    frame: Image.Image, top_text: str | None, bottom_text: str | None
) -> Image.Image:
    """Return a copy of `frame` with the Caption drawn in Meme style.

    Both texts are fitted before anything is drawn; raises `CaptionTooLong` with `field` set
    to "top_text" or "bottom_text" if one does not fit.
    """
    width, height = frame.size
    top = _fit(top_text, "top_text", width, height)
    bottom = _fit(bottom_text, "bottom_text", width, height)
    meme = frame.copy()
    margin = max(4, height // 40)
    draw = ImageDraw.Draw(meme)

    def write(xy: tuple[float, float], caption: FittedCaption, anchor: str) -> None:
        draw.multiline_text(
            xy,
            "\n".join(caption.lines),
            anchor=anchor,
            font=_font(caption.size),
            fill=FILL,
            spacing=LINE_SPACING,
            align="center",
            stroke_width=stroke_width(caption.size),
            stroke_fill=OUTLINE,
        )

    if top:
        write((width / 2, margin), top, "ma")
    if bottom:
        write((width / 2, height - margin), bottom, "md")
    return meme
