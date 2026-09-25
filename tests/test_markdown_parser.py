from __future__ import annotations

from pathlib import Path

from bmstu_docx.markdown_parser import MarkdownParser
from bmstu_docx.models import HeadingBlock, ImageBlock, ParagraphBlock, TableBlock


def test_parser_attaches_table_caption() -> None:
    parser = MarkdownParser()
    blocks = parser.parse("Table 1 - Caption\n\n| A | B |\n| - | - |\n| 1 | 2 |\n")

    assert len(blocks) == 1
    assert isinstance(blocks[0], TableBlock)
    assert blocks[0].caption is not None
    assert blocks[0].caption.text == "Table 1 - Caption"


def test_parser_attaches_figure_caption_and_explanatory_text(tmp_path: Path) -> None:
    image_path = tmp_path / "img.png"
    image_path.write_bytes(b"fake")
    parser = MarkdownParser()
    markdown = "![alt](img.png)\n\nOrdinary explanation.\n\nFigure 1 - Caption\n"

    blocks = parser.parse(markdown, base_path=tmp_path)

    assert len(blocks) == 1
    assert isinstance(blocks[0], ImageBlock)
    assert blocks[0].caption is not None
    assert blocks[0].caption.text == "Figure 1 - Caption"
    assert blocks[0].explanatory is not None
    assert blocks[0].explanatory.text == "Ordinary explanation."


def test_parser_marks_structural_heading() -> None:
    parser = MarkdownParser()
    blocks = parser.parse("# ВВЕДЕНИЕ\n\nТекст.\n")

    assert isinstance(blocks[0], HeadingBlock)
    assert blocks[0].structural is True
    assert isinstance(blocks[1], ParagraphBlock)


def test_parser_keeps_image_inside_table_cell(tmp_path: Path) -> None:
    parser = MarkdownParser()
    markdown = "| A | B |\n| - | - |\n| ![cap](img.png) | text |\n"

    blocks = parser.parse(markdown, base_path=tmp_path)

    assert isinstance(blocks[0], TableBlock)
    cell = blocks[0].rows[1].cells[0]
    images = [span for span in cell.spans if span.image_path is not None]
    assert len(images) == 1
    assert images[0].image_path is not None
    assert images[0].image_path.endswith("img.png")
    assert images[0].alt_text == "cap"


def test_parser_keeps_inline_image(tmp_path: Path) -> None:
    parser = MarkdownParser()
    blocks = parser.parse("Text ![alt](img.png) more.\n", base_path=tmp_path)

    assert isinstance(blocks[0], ParagraphBlock)
    images = [span for span in blocks[0].spans if span.image_path is not None]
    assert len(images) == 1
    assert images[0].alt_text == "alt"


def test_parser_treats_inline_code_as_regular_text() -> None:
    parser = MarkdownParser()
    blocks = parser.parse("Текст с `inline_code()` внутри.\n")

    assert len(blocks) == 1
    assert isinstance(blocks[0], ParagraphBlock)
    assert blocks[0].text == "Текст с inline_code() внутри."
    assert len(blocks[0].spans) == 1
    assert blocks[0].spans[0].bold is False
    assert blocks[0].spans[0].italic is False
