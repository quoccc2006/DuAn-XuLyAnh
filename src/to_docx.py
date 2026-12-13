"""Chuyen cac file .md trong docs/ thanh .docx tuong ung (cap nhat ban cu)."""
import os
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
OUT = os.path.join(DOCS, "docs")
FILES = ["report", "RESULTS_FINAL", "algorithm_detail", "papers_review",
         "PLAN_CHI_TIET", "SLIDES", "THUYET_TRINH"]


def clean(s):
    """Bo markup markdown don gian, giu no dung text."""
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
    s = re.sub(r"`(.+?)`", r"\1", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = s.replace("⚠️", "").replace("✅", "[x]").replace("❌", "[-]").replace("→", "->")
    return s.strip()


def is_sep(line):
    return bool(re.fullmatch(r"\s*\|?[\s:\-|]+\|?\s*", line)) and "-" in line


def add_table(doc, rows):
    data = [[clean(c) for c in r.strip().strip("|").split("|")] for r in rows
            if not is_sep(r)]
    if not data:
        return
    n = max(len(r) for r in data)
    t = doc.add_table(rows=0, cols=n)
    t.style = "Table Grid"
    for r in data:
        cells = t.add_row().cells
        for i in range(n):
            cells[i].text = r[i] if i < len(r) else ""
    doc.add_paragraph()


def convert(name):
    src = os.path.join(DOCS, name + ".md")
    if not os.path.exists(src):
        return
    doc = Document()
    doc.styles["Normal"].font.name = "Times New Roman"
    doc.styles["Normal"].font.size = None
    lines = open(src, encoding="utf-8").read().splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if line.startswith("```"):
            i += 1
            code = []
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            p = doc.add_paragraph()
            r = p.add_run("\n".join(code))
            r.font.name = "Consolas"
            i += 1
            continue
        if line.lstrip().startswith("|") and i + 1 < len(lines) and is_sep(lines[i + 1]):
            rows = [line]
            i += 1
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(lines[i])
                i += 1
            add_table(doc, rows)
            continue
        if not line.strip():
            i += 1
            continue
        if line.startswith("#"):
            lvl = len(line) - len(line.lstrip("#"))
            p = doc.add_heading(clean(line.lstrip("#")), level=min(lvl, 4))
        elif re.match(r"^\s*[-*] ", line):
            p = doc.add_paragraph(clean(re.sub(r"^\s*[-*] ", "", line)), style="List Bullet")
        elif re.match(r"^\s*\d+\. ", line):
            p = doc.add_paragraph(clean(re.sub(r"^\s*\d+\. ", "", line)), style="List Number")
        elif line.startswith("> "):
            p = doc.add_paragraph(clean(line[2:]))
            from docx.shared import Inches
            p.paragraph_format.left_indent = Inches(0.2)
        else:
            p = doc.add_paragraph(clean(line))
            if line.startswith("!["):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        i += 1
    dest = os.path.join(OUT, name + ".docx")
    doc.save(dest)
    print("Da luu", dest)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in FILES:
        convert(f)
