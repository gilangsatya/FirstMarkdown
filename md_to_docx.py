"""Konversi Markdown sederhana menjadi file .docx.

Mendukung: heading (#..######), paragraf, daftar bullet (- atau *), daftar bernomor (1.),
tabel pipa (| a | b |), blok kode (```), dan penebalan/miring inline (**x**, *x*).
Ini bukan parser Markdown lengkap; cukup untuk catatan dan laporan dari JadiMD.
"""

import io
import re

from docx import Document
from docx.shared import Pt
from docx.enum.table import WD_TABLE_ALIGNMENT

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
BULLET_RE = re.compile(r"^\s*[-*+]\s+(.*)$")
NUMBERED_RE = re.compile(r"^\s*\d+[.)]\s+(.*)$")
TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")
INLINE_RE = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`)")


def _add_inline(paragraph, text: str) -> None:
    """Tambahkan teks dengan penebalan, miring, dan kode inline."""
    for part in INLINE_RE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            run = paragraph.add_run(part[1:-1])
            run.italic = True
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
        else:
            paragraph.add_run(part)


def _split_row(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [cell.strip() for cell in line.split("|")]


def markdown_to_docx_bytes(markdown_text: str) -> bytes:
    doc = Document()
    doc.styles["Normal"].font.size = Pt(11)

    lines = markdown_text.replace("\r\n", "\n").split("\n")
    i = 0
    in_code = False
    code_buffer: list[str] = []

    while i < len(lines):
        line = lines[i]

        if line.strip().startswith("```"):
            if in_code:
                para = doc.add_paragraph()
                run = para.add_run("\n".join(code_buffer))
                run.font.name = "Consolas"
                run.font.size = Pt(9.5)
                code_buffer = []
                in_code = False
            else:
                in_code = True
            i += 1
            continue

        if in_code:
            code_buffer.append(line)
            i += 1
            continue

        if not line.strip():
            i += 1
            continue

        heading = HEADING_RE.match(line)
        if heading:
            level = min(len(heading.group(1)), 4)
            doc.add_heading(heading.group(2).strip(), level=level)
            i += 1
            continue

        # Tabel: baris kepala diikuti baris pemisah |---|
        if "|" in line and i + 1 < len(lines) and TABLE_SEP_RE.match(lines[i + 1]):
            header = _split_row(line)
            rows = []
            i += 2
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                rows.append(_split_row(lines[i]))
                i += 1
            table = doc.add_table(rows=1, cols=len(header))
            table.style = "Table Grid"
            table.alignment = WD_TABLE_ALIGNMENT.LEFT
            for idx, cell_text in enumerate(header):
                cell = table.rows[0].cells[idx]
                cell.text = ""
                _add_inline(cell.paragraphs[0], cell_text)
                for run in cell.paragraphs[0].runs:
                    run.bold = True
            for row in rows:
                cells = table.add_row().cells
                for idx in range(len(header)):
                    value = row[idx] if idx < len(row) else ""
                    cells[idx].text = ""
                    _add_inline(cells[idx].paragraphs[0], value)
            continue

        bullet = BULLET_RE.match(line)
        if bullet:
            para = doc.add_paragraph(style="List Bullet")
            _add_inline(para, bullet.group(1).strip())
            i += 1
            continue

        numbered = NUMBERED_RE.match(line)
        if numbered:
            para = doc.add_paragraph(style="List Number")
            _add_inline(para, numbered.group(1).strip())
            i += 1
            continue

        para = doc.add_paragraph()
        _add_inline(para, line.strip())
        i += 1

    if in_code and code_buffer:
        para = doc.add_paragraph()
        run = para.add_run("\n".join(code_buffer))
        run.font.name = "Consolas"

    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()
