# PDFOPS

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![pdfplumber](https://img.shields.io/badge/pdfplumber-Extraction%20%26%20Tables-green)
![Status](https://img.shields.io/badge/Status-Active%20Development-orange)

A structured Python toolkit and engineering reference for **PDF text extraction, structured table parsing, visual layout debugging, and library benchmarking**. Built to test and compare extraction pipelines—starting with `pdfplumber` and scaling toward high-throughput `PyMuPDF` (`pymupdf4llm`) workflows for LLM and RAG ingestion.

---

## Table of Contents

- [Project Structure](#project-structure)
- [Library Comparison](#library-comparison)
- [Core Operations (`pdf_ops.py`)](#core-operations-pdf_opspy)
- [Visual Debugging](#visual-debugging)
- [Getting Started](#getting-started)
- [Usage Examples](#usage-examples)
- [Known Gotchas & Best Practices](#known-gotchas--best-practices)
- [Roadmap](#roadmap)

---

## Project Structure

```text
PDFOPS/
├── .venv/                                  # Isolated Python virtual environment (gitignored)
├── assets/
│   └── ATTENTION IS ALL YOU NEED_2.png     # 300 DPI rendered page with table-finder debug overlay
├── notes/
│   └── info.md                             # Architectural notes & library decision matrix
├── pdfplumber/
│   └── pdf_ops.py                          # Core pdfplumber extraction, search, and debug utilities
├── .gitignore                              # Excludes .venv, __pycache__, and local artifacts
├── requirements.txt                        # Project dependencies
└── README.md                               # Project documentation
```

---

## Library Comparison

A quick reference from `notes/info.md` on choosing the right engine for your pipeline:

| Feature | `PyMuPDF` (`pymupdf`) | `pdfplumber` | `pdfminer.six` |
| :--- | :--- | :--- | :--- |
| **Underlying Engine** | C / C++ (`MuPDF`) | Pure Python (wraps `pdfminer`) | Pure Python |
| **Speed** | **Blazing fast** (ms/page) | Slow (seconds/page) | Slow (seconds/page) |
| **Table Extraction** | Good (`page.find_tables()`), less tunable | **Best-in-class** for complex, borderless, or irregular tables | None built-in |
| **LLM / RAG Readiness** | **Best** (via `pymupdf4llm` for clean Markdown & headers) | Good, requires manual formatting | Poor, requires heavy post-processing |
| **License** | **AGPL-3.0** (Commercial license for closed-source) | MIT (Permissive) | MIT (Permissive) |
| **Extra Capabilities** | Page rendering, PDF editing, merging, annotations | Visual debugging overlays | Low-level character/font tree inspection |

> **Rule of Thumb:** Use **PyMuPDF** for high-volume text extraction and RAG pipelines; fall back to **pdfplumber** for complex tables, visual layout debugging, or strict MIT licensing requirements.

---

## Core Operations (`pdf_ops.py`)

All current extraction primitives live in `pdfplumber/pdf_ops.py`.

### 1. `load_file(path, password=None, laparams={"line_overlap": 1})`
Opens a PDF document with optional password decryption and custom `pdfminer` layout analysis parameters (`laparams`).
- **Parameters:**
  - `path` (`str`): Path to the target PDF file.
  - `password` (`str | None`): Password for encrypted PDFs.
  - `laparams` (`dict`): Layout tuning parameters passed to `pdfminer.six`.
- **Returns:** Tuple of `(page, metadata)` for the first page and document metadata dictionary.

### 2. `to_image(path)`
Renders a target page at **300 DPI**, overlays `pdfplumber`'s table-detection grid via `debug_tablefinder()`, displays a live preview, and saves the output image to `assets/`.
- **Use Case:** Inspecting why a table extractor missed a column or merged cell before tuning `table_settings`.

### 3. `extract(path)`
Runs multiple text extraction strategies on a page in a single pass:
- `extract_text()` — Standard layout-aware text extraction.
- `extract_text_simple()` — Faster, minimal-heuristic extraction.
- `extract_words()` — Word-level dictionaries with bounding boxes (`x0`, `top`, `x1`, `bottom`).
- `extract_text_lines()` — Line-grouped text objects.
- `search('embedding', regex=True, case=True)` — Case-sensitive regex matching with coordinate results.

### 4. `tables(path)`
Runs `page.find_tables()` to detect table boundaries and return `Table` objects for inspection or downstream `.extract()` calls.

---

## Visual Debugging

`to_image()` outputs annotated renders directly into `assets/` so you can visually verify detected edges, intersections, and table cells:

![Table Finder Debug Output](assets/ATTENTION%20IS%20ALL%20YOU%20NEED_2.png)

- **Red lines:** Detected table edges
- **Blue circles:** Line intersections
- **Shaded cells:** Identified table regions

---

## Getting Started

### Prerequisites
- Python **3.10+**
- `pip`

### Installation

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd PDFOPS
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   ```
   - **Windows (PowerShell):**
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   - **Windows (CMD):**
     ```cmd
     .venv\Scripts\activate.bat
     ```
   - **macOS / Linux:**
     ```bash
     source .venv/bin/activate
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## Usage Examples

Update the file paths at the bottom of `pdfplumber/pdf_ops.py` to point to your local PDFs, then run:

```bash
python pdfplumber/pdf_ops.py
```

Or import individual helpers in your own script:

```python
from pdf_ops import extract, tables, to_image

# Extract text, words, lines, and regex matches
text, simple_text, words, lines, matches = extract(r"path/to/document.pdf")

# Detect tables on page 1
detected_tables = tables(r"path/to/course_content.pdf")
```

---

## Known Gotchas & Best Practices

- **Folder Naming Collision:** The local directory `pdfplumber/` shares the same name as the installed `pdfplumber` package. Running Python from the root directory with `pdfplumber` on `sys.path` can cause import shadowing (`ImportError` / `AttributeError`). If you encounter this, rename the folder to `pdfplumber_ops/` or `src/pdfplumber_ops/`.
- **Context Manager Lifecycle:** `pdfplumber.open()` closes the underlying file handle when exiting a `with` block. Always perform `.extract_text()` or `.extract_tables()` *inside* the `with` block rather than returning a `Page` object for later use.
- **Output Directories:** Ensure the `assets/` directory exists before calling `im.save()`, or use `pathlib.Path(...).parent.mkdir(parents=True, exist_ok=True)`.

---

## Roadmap

- [x] Core `pdfplumber` text, word, line, and regex extraction
- [x] 300 DPI visual table debugging pipeline
- [x] Library comparison notes (`notes/info.md`)
- [ ] Add `extract_tables()` with custom `table_settings` for borderless tables
- [ ] Add `pymupdf/` module for high-speed extraction and `pymupdf4llm` Markdown conversion
- [ ] Add CLI interface (`argparse` / `typer`) to pass PDF paths and page ranges from the terminal
- [ ] Benchmark `pdfplumber` vs. `PyMuPDF` speed and accuracy on multi-page PDFs
````[cite: 1, 2]
