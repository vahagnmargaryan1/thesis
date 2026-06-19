#!/usr/bin/env python3
"""
Convert thesis_draft_hy.md (Armenian master's thesis) to .docx using python-docx.

Handles:
- # / ## / ### headers (Heading 1/2/3)
- Paragraphs with **bold**, *italic*, `inline code`, and images on their own line
- Markdown tables (| ... |)
- ``` code blocks
- ![alt](path/to/png) image embeds (resolves paths relative to thesis root)
- horizontal rules (---) → page break-style separator
- bullet/numbered lists (- / 1.)
- Captions like "**Նկար 3.x.** ..." kept as italicised paragraph

Output: thesis_draft_hy.docx

Usage:
  python md_to_docx.py [--input PATH.md] [--output PATH.docx]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path("/Users/vahagnmargaryan/gromacs/thesis")
DEFAULT_INPUT = ROOT / "thesis_draft_hy.md"
DEFAULT_OUTPUT = ROOT / "thesis_draft_hy.docx"

# ---------------- inline parsing ------------------------------------------ #

INLINE_RE = re.compile(
    r"(\*\*[^*]+\*\*|\*[^*\n]+\*|`[^`]+`)"
)


def add_inline_runs(paragraph, text: str) -> None:
    """Append runs to paragraph, parsing **bold**, *italic*, `code`."""
    pos = 0
    for m in INLINE_RE.finditer(text):
        if m.start() > pos:
            paragraph.add_run(text[pos:m.start()])
        token = m.group(1)
        if token.startswith("**") and token.endswith("**"):
            r = paragraph.add_run(token[2:-2])
            r.bold = True
        elif token.startswith("*") and token.endswith("*"):
            r = paragraph.add_run(token[1:-1])
            r.italic = True
        elif token.startswith("`") and token.endswith("`"):
            r = paragraph.add_run(token[1:-1])
            r.font.name = "Consolas"
            r.font.color.rgb = RGBColor(0x40, 0x40, 0x40)
        pos = m.end()
    if pos < len(text):
        paragraph.add_run(text[pos:])


# ---------------- table parsing -------------------------------------------- #

def parse_table_rows(lines: list[str], start: int) -> tuple[list[list[str]], int]:
    """Parse a contiguous markdown table starting at lines[start].
    Returns (rows, next_index)."""
    rows: list[list[str]] = []
    i = start
    while i < len(lines):
        line = lines[i]
        if not line.strip().startswith("|"):
            break
        # Skip the alignment row (--- | ---)
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        is_sep = all(re.match(r":?-+:?", c) for c in cells if c)
        if not is_sep:
            rows.append(cells)
        i += 1
    return rows, i


def add_table(doc: Document, rows: list[list[str]]) -> None:
    if not rows:
        return
    ncols = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=ncols)
    table.style = "Light Grid Accent 1"
    for r_idx, row in enumerate(rows):
        for c_idx in range(ncols):
            cell = table.rows[r_idx].cells[c_idx]
            text = row[c_idx] if c_idx < len(row) else ""
            cell.text = ""
            p = cell.paragraphs[0]
            add_inline_runs(p, text)
            for run in p.runs:
                run.font.size = Pt(9)
                if r_idx == 0:
                    run.bold = True


# ---------------- image embedding ----------------------------------------- #

IMG_RE = re.compile(r"^!\[[^\]]*\]\(([^)]+)\)\s*$")


def add_image_block(doc: Document, path: str) -> None:
    img_path = (ROOT / path).resolve() if not Path(path).is_absolute() else Path(path)
    if not img_path.exists():
        # Insert a placeholder paragraph
        p = doc.add_paragraph()
        r = p.add_run(f"[Missing image: {path}]")
        r.italic = True
        return
    try:
        doc.add_picture(str(img_path), width=Cm(15))
    except Exception as e:
        p = doc.add_paragraph()
        r = p.add_run(f"[Image load failed: {path} — {e}]")
        r.italic = True
        return
    last = doc.paragraphs[-1]
    last.alignment = WD_ALIGN_PARAGRAPH.CENTER


# ---------------- main converter ------------------------------------------ #

def convert(md_path: Path, out_path: Path) -> None:
    doc = Document()
    # Default font for the entire doc — Armenian-friendly
    style = doc.styles["Normal"]
    style.font.name = "Sylfaen"
    style.font.size = Pt(11)

    # Tighter margins for an A4 thesis
    for section in doc.sections:
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.0)

    lines = md_path.read_text(encoding="utf-8").splitlines()

    in_code = False
    code_lines: list[str] = []
    in_para = False
    para_buf: list[str] = []

    def flush_para() -> None:
        nonlocal in_para, para_buf
        if not para_buf:
            in_para = False
            return
        text = " ".join(para_buf).strip()
        para_buf = []
        in_para = False
        if not text:
            return
        p = doc.add_paragraph()
        # Check for caption start (e.g. "**Նկար 3.x.** ...")
        if text.startswith("**Նկար") or text.startswith("**Աղյուսակ"):
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_inline_runs(p, text)
            for run in p.runs:
                run.font.size = Pt(10)
                run.italic = True
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_inline_runs(p, text)

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Code fence
        if stripped.startswith("```"):
            if in_code:
                # Close
                in_code = False
                p = doc.add_paragraph()
                r = p.add_run("\n".join(code_lines))
                r.font.name = "Consolas"
                r.font.size = Pt(9)
                code_lines = []
            else:
                flush_para()
                in_code = True
            i += 1
            continue
        if in_code:
            code_lines.append(line)
            i += 1
            continue

        # Image on its own line
        m = IMG_RE.match(stripped)
        if m:
            flush_para()
            add_image_block(doc, m.group(1))
            i += 1
            continue

        # Horizontal rule
        if stripped in ("---", "***", "___"):
            flush_para()
            doc.add_paragraph()  # blank spacer
            i += 1
            continue

        # Headers
        if stripped.startswith("# "):
            flush_para()
            doc.add_heading(stripped[2:], level=1)
            i += 1
            continue
        if stripped.startswith("## "):
            flush_para()
            doc.add_heading(stripped[3:], level=2)
            i += 1
            continue
        if stripped.startswith("### "):
            flush_para()
            doc.add_heading(stripped[4:], level=3)
            i += 1
            continue
        if stripped.startswith("#### "):
            flush_para()
            doc.add_heading(stripped[5:], level=4)
            i += 1
            continue

        # Tables
        if stripped.startswith("|"):
            flush_para()
            rows, next_i = parse_table_rows(lines, i)
            if rows:
                add_table(doc, rows)
                i = next_i
                continue

        # Bullet list
        if stripped.startswith("* ") or stripped.startswith("- "):
            flush_para()
            text = stripped[2:]
            p = doc.add_paragraph(style="List Bullet")
            add_inline_runs(p, text)
            i += 1
            continue

        # Numbered list (start with digit. )
        m_num = re.match(r"^\d+\.\s+(.*)", stripped)
        if m_num:
            flush_para()
            p = doc.add_paragraph(style="List Number")
            add_inline_runs(p, m_num.group(1))
            i += 1
            continue

        # Blank line — flush paragraph
        if not stripped:
            flush_para()
            i += 1
            continue

        # Otherwise — accumulate paragraph
        para_buf.append(stripped)
        in_para = True
        i += 1

    flush_para()
    doc.save(str(out_path))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    ap.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = ap.parse_args()

    if not args.input.exists():
        print("Input not found:", args.input, file=sys.stderr)
        return 1

    convert(args.input, args.output)
    print("Wrote", args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
