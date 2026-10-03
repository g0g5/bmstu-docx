## Project Overview
`bmstu-docx` converts Markdown reports into BMSTU-style `.docx` documents (A4, GOST-ish margins, Times New Roman 14 pt, captions, structural headings) using a focused Markdown subset parsed with `markdown-it-py` and rendered with `python-docx`.

## Tech Stack
- Language: Python `>=3.12` (src layout, `from __future__ import annotations` everywhere)
- Runtime / Framework: plain library + argparse CLI (no web framework, no async)
- Key Dependencies: `markdown-it-py` (Markdown tokenizing), `python-docx` (DOCX generation); `pytest` for dev
- Package Manager: `uv` (committed `uv.lock`); build backend Hatchling

## Structural Map
```
bmstu-docx/
|- pyproject.toml               # Metadata, deps, `bmstu-docx` console script, Hatchling build
|- uv.lock                      # Committed lockfile; source of truth for pinned versions
|- README.md                    # Install, CLI, Python API, supported Markdown, limitations
|- src/bmstu_docx/              # The package (src layout)
|  |- __init__.py               # Public API: convert_file, convert_markdown_text
|  |- cli.py                    # argparse entrypoint `main` behind the console script
|  |- converter.py              # Orchestration: parser -> renderer -> save
|  |- config.py                 # DocumentConfig dataclass (margins/fonts/sizes) + DEFAULT_CONFIG
|  |- models.py                 # Internal Block dataclass hierarchy (paragraph/heading/table/image/...)
|  |- markdown_parser.py        # markdown-it-py tokens -> list[Block]; caption + structural-heading regexes
|  |- docx_renderer.py          # Renders blocks into a python-docx Document; images and tables
|  \- docx_styles.py            # Page setup, named `Bmstu*` styles, footer page-number field
|- tests/                       # pytest suite
|  |- conftest.py               # Inserts src/ into sys.path so the package need not be installed
|  |- test_cli.py               # CLI output-path and file-creation behavior
|  |- test_markdown_parser.py   # Captions, structural headings, inline images, code-as-text
|  \- test_renderer_basic.py    # Page setup, image embedding, font application in the DOCX
\- examples/                    # Sample Markdown inputs (basic, lists-code, table-image, full) + sample.png
```

## Development Guide
### Commands
```
# Create/sync the dev environment (dev dependency group is included by default)
uv sync

# Run the full test suite
uv run pytest

# Run a single test file, or a single test
uv run pytest tests/test_markdown_parser.py
uv run pytest tests/test_cli.py::test_cli_creates_output_file

# Run the CLI against an example
uv run bmstu-docx examples/basic.md
uv run bmstu-docx examples/full.md -o out/full.docx
```
- No linter, formatter, or typechecker is configured (no ruff/black/mypy, no CI config) — do not assume such commands exist.
- `tests/conftest.py` puts `src/` on `sys.path`, so `uv sync` alone is enough to run tests.

### Workflows
[No content yet.]

## Notes
- Everything goes through `uv` (`uv sync`, `uv run ...`); `uv.lock` is committed and kept in sync.
- The parser targets a practical subset of Markdown, not full CommonMark. Caption and structural-heading detection is regex-literal in `markdown_parser.py` (`TABLE_CAPTION_RE`, `FIGURE_CAPTION_RE`, `STRUCTURAL_HEADINGS`); extending supported syntax usually means editing that module plus `docx_renderer.py` / `docx_styles.py`.
- All style and layout values are centralized in `config.py` (`DocumentConfig` / `DEFAULT_CONFIG`); renderer and styles read from it, and the public API accepts a custom config. Only the fixed default profile is reachable from the CLI.
- Image embedding requires local paths that resolve relative to the input Markdown file.
- Blocks are modeled as dataclasses with `slots=True` in `models.py`; parsing and rendering are separate stages joined by `converter.py`.
- The README's "Project structure" list omits `config.py` and `models.py`, which exist and are architecturally central.
