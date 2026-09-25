from __future__ import annotations

from pathlib import Path

from docx import Document

from bmstu_docx.config import DEFAULT_CONFIG
from bmstu_docx.converter import convert_markdown_text
from bmstu_docx.docx_renderer import DocxRenderer
from bmstu_docx.models import HeadingBlock, InlineSpan, ParagraphBlock

EXAMPLES_DIR = Path(__file__).resolve().parents[1] / "examples"


def test_renderer_applies_page_setup_and_writes_docx(tmp_path: Path) -> None:
    blocks = [
        HeadingBlock(level=1, spans=[InlineSpan("ВВЕДЕНИЕ")], structural=True),
        ParagraphBlock(spans=[InlineSpan("Основной текст.")]),
    ]
    output_file = tmp_path / "output.docx"

    renderer = DocxRenderer()
    renderer.save(blocks, output_file)

    assert output_file.exists()

    document = Document(str(output_file))
    section = document.sections[0]
    assert round(section.left_margin.cm, 2) == 3.0
    assert round(section.right_margin.cm, 2) == 1.0
    assert document.paragraphs[0].text == "ВВЕДЕНИЕ"
    assert document.paragraphs[1].text == "Основной текст."


def test_renderer_embeds_image_inside_table_cell(tmp_path: Path) -> None:
    markdown = "| A |\n| - |\n| ![cap](sample.png) |\n"
    output_file = tmp_path / "table-image.docx"

    convert_markdown_text(markdown, output_file, base_path=EXAMPLES_DIR)

    document = Document(str(output_file))
    assert len(document.inline_shapes) == 1


def test_renderer_uses_alt_text_as_figure_caption(tmp_path: Path) -> None:
    markdown = "![Рисунок 1 - Подпись](sample.png)\n"
    output_file = tmp_path / "alt-caption.docx"

    convert_markdown_text(markdown, output_file, base_path=EXAMPLES_DIR)

    document = Document(str(output_file))
    paragraphs = [paragraph.text for paragraph in document.paragraphs]
    assert "Рисунок 1 - Подпись" in paragraphs


def test_renderer_uses_body_font_for_inline_code_text(tmp_path: Path) -> None:
    blocks = [ParagraphBlock(spans=[InlineSpan("Текст с inline_code() внутри.")])]
    output_file = tmp_path / "output-inline.docx"

    renderer = DocxRenderer()
    renderer.save(blocks, output_file)

    document = Document(str(output_file))
    run = document.paragraphs[0].runs[0]

    assert document.paragraphs[0].text == "Текст с inline_code() внутри."
    assert run.font.name == DEFAULT_CONFIG.body_font_name
