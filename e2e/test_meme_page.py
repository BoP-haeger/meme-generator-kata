"""The meme page in a real browser (pytest-playwright)."""

from pathlib import Path

import pytest
from PIL import Image
from playwright.sync_api import Page, expect


def test_jpeg_with_top_text_shows_meme(page: Page, jpeg_path: Path) -> None:
    page.goto("/")
    page.get_by_label("Image").set_input_files(jpeg_path)
    page.get_by_label("Top text").fill("hello")
    page.get_by_role("button", name="Create meme").click()

    meme = page.get_by_role("img", name="Meme")
    expect(meme).to_be_visible()
    expect(meme).to_have_js_property("naturalWidth", 800)


# F3: 150 characters, and one word with 60 characters that does not fit on 400 × 400 px.
TEXT_150 = (
    "When the coffee machine breaks on Monday morning and the whole office pretends that "
    "everything is fine while the deadline is still due today for sure!"
)
WORD_60 = "Donaudampfschifffahrtsgesellschaftskapitaenskajuetenschluess"


@pytest.fixture
def square_jpeg_path(tmp_path: Path) -> Path:
    path = tmp_path / "square-400.jpg"
    Image.new("RGB", (400, 400), "teal").save(path, format="JPEG")
    return path


def test_caption_too_long_shows_message(page: Page, square_jpeg_path: Path) -> None:
    """T14, F3 AK 4."""
    page.goto("/")
    page.get_by_label("Image").set_input_files(square_jpeg_path)
    page.get_by_label("Top text").fill(WORD_60)
    page.get_by_role("button", name="Create meme").click()

    alert = page.get_by_role("alert")
    expect(alert).to_be_visible()
    expect(alert).to_contain_text("422")
    expect(alert).to_contain_text("Top text")
    expect(page.get_by_role("img", name="Meme")).to_be_hidden()


def test_150_characters_show_meme(page: Page, square_jpeg_path: Path) -> None:
    """T15, F3 Prüffall 1."""
    page.goto("/")
    page.get_by_label("Image").set_input_files(square_jpeg_path)
    page.get_by_label("Top text").fill(TEXT_150)
    page.get_by_role("button", name="Create meme").click()

    meme = page.get_by_role("img", name="Meme")
    expect(meme).to_be_visible()
    expect(meme).to_have_js_property("naturalWidth", 400)
