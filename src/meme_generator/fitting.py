"""Caption fitting: font size, outline width, word wrapping and shrinking.

The font shrinks linearly in 1-px steps from the initial size down to the lower limit. The
first size at which the greedily wrapped block fits wins.
"""

from collections.abc import Callable
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont

MAX_LINE_WIDTH_RATIO = 0.9
LINE_SPACING = 4  # Pillow's default for multiline text; rendering draws with the same value

_DRAW = ImageDraw.Draw(Image.new("RGB", (1, 1)))


def initial_font_size(image_height: int) -> int:
    return max(14, image_height // 10)


def min_font_size(image_height: int) -> int:
    return max(14, image_height // 30)


def stroke_width(font_size: int) -> int:
    return max(1, font_size // 15)


class CaptionTooLong(Exception):
    """Der Text passt auch bei der Untergrenze nicht."""

    def __init__(self, field: str | None = None) -> None:
        super().__init__(field or "caption")
        self.field = field


@dataclass(frozen=True)
class FittedCaption:
    lines: tuple[str, ...]  # Großbuchstaben, ohne führende/folgende Leerzeichen
    size: int  # Schriftgröße in px


def _ink_width(line: str, font: ImageFont.FreeTypeFont, outline: int) -> float:
    left, _, right, _ = _DRAW.textbbox((0, 0), line, font=font, stroke_width=outline)
    return right - left


def _block_height(lines: tuple[str, ...], font: ImageFont.FreeTypeFont, outline: int) -> float:
    """Height of the block as Pillow draws it, outline and line spacing included."""
    _, top, _, bottom = _DRAW.multiline_textbbox(
        (0, 0),
        "\n".join(lines),
        font=font,
        anchor="ma",
        spacing=LINE_SPACING,
        align="center",
        stroke_width=outline,
    )
    return bottom - top


def _wrap(
    words: list[str], font: ImageFont.FreeTypeFont, outline: int, max_width: float
) -> tuple[str, ...] | None:
    """Greedy wrap: as many words per line as fit. None if a single word is too wide."""
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}" if current else word
        if _ink_width(candidate, font, outline) <= max_width:
            current = candidate
        elif not current or _ink_width(word, font, outline) > max_width:
            return None
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return tuple(lines)


def fit_caption(
    text: str,
    image_width: int,
    image_height: int,
    font_for_size: Callable[[int], ImageFont.FreeTypeFont],
) -> FittedCaption:
    """Wrap `text` at spaces and pick the largest font size at which the block fits."""
    words = text.upper().split()
    max_width = MAX_LINE_WIDTH_RATIO * image_width
    max_height = image_height // 4
    for size in range(initial_font_size(image_height), min_font_size(image_height) - 1, -1):
        font = font_for_size(size)
        outline = stroke_width(size)
        lines = _wrap(words, font, outline, max_width)
        if lines is not None and _block_height(lines, font, outline) <= max_height:
            return FittedCaption(lines=lines, size=size)
    raise CaptionTooLong()
