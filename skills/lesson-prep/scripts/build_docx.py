#!/usr/bin/env python3
"""Build a right-to-left Arabic lesson plan as .docx from a JSON spec.

Use it when there is no template, or when the template can't be filled in place
(a photo/scan of a form, a flat PDF). Recreate the template's structure in the
spec: same headings, same table columns, same order.

  build_docx.py SPEC.json OUT.docx

SPEC.json:
{
  "title": "تحضير درس: الدورة المائية",
  "subtitle": "العلوم - الصف الخامس",                      (optional)
  "landscape": false,                                      (optional)
  "font": "Arial", "size": 12,                             (optional)
  "title_color": "000000", "header_fill": "CCE5D6", "label_fill": "EEEEEE",
                                                           (optional: match a photographed template's colours)
  "blocks": [
    {"type": "info",  "rows": [["المادة", "العلوم"], ["الصف", "الخامس"], ["المدة", "45 دقيقة"]], "cols": 2,
                      "widths": [2, 5, 2, 5]},                (widths optional, relative)
    {"type": "heading", "text": "الأهداف"},
    {"type": "bullets", "items": ["...", "..."]},
    {"type": "numbered", "items": ["...", "..."]},
    {"type": "paragraph", "text": "..."},
    {"type": "table", "header": ["المرحلة", "الزمن", "دور المعلم", "دور المتعلم"],
                      "rows": [["التهيئة", "5 د", "...", "..."]], "widths": [3, 2, 6, 6],
                      "header_fill": "CCE5D6"},               (header_fill optional, per table)
    {"type": "signature", "items": ["المعلم: ............", "رئيس القسم: ............"]},
    {"type": "pagebreak"}                                   (e.g. between lessons)
  ]
}
"info" draws a label/value grid; "cols" is how many label/value pairs per row.
Cell text may be a list of strings (one line each).
"""
import json
import sys

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HEADER_FILL = "D9E2F3"
LABEL_FILL = "F2F2F2"


def rtl_paragraph(p, align=WD_ALIGN_PARAGRAPH.RIGHT):
    pPr = p._p.get_or_add_pPr()
    if pPr.find(qn("w:bidi")) is None:
        pPr.insert(0, OxmlElement("w:bidi"))
    p.alignment = align
    p.paragraph_format.space_after = Pt(2)


def styled_run(p, text, font, size, bold=False, color=None):
    run = p.add_run(text)
    run.font.name = font
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    rPr = run._r.get_or_add_rPr()
    fonts = rPr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rPr.insert(0, fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        fonts.set(qn(attr), font)
    rPr.append(OxmlElement("w:rtl"))
    szcs = OxmlElement("w:szCs")
    szcs.set(qn("w:val"), str(int(size * 2)))
    rPr.append(szcs)
    if bold:
        rPr.append(OxmlElement("w:bCs"))
    return run


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def rtl_table(table):
    tblPr = table._tbl.tblPr
    bidi = OxmlElement("w:bidiVisual")
    tblPr.append(bidi)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER


def fill_cell(cell, value, font, size, bold=False):
    lines = value if isinstance(value, list) else str(value).split("\n")
    first = True
    for line in lines:
        p = cell.paragraphs[0] if first else cell.add_paragraph()
        first = False
        rtl_paragraph(p)
        styled_run(p, str(line), font, size, bold)


def set_widths(table, widths, section):
    """Relative column widths, written to the table grid AND each cell.
    Word reads the cells, LibreOffice reads the grid; setting both keeps them equal."""
    if not widths:
        return
    usable = section.page_width - section.left_margin - section.right_margin
    total = sum(widths)
    twips = [int(usable * w / total) for w in widths]
    table.autofit = False
    tblPr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    grid = table._tbl.tblGrid
    for col, w in zip(grid.findall(qn("w:gridCol")), twips):
        col.set(qn("w:w"), str(int(w / 635)))  # EMU -> twentieths of a point
    for row in table.rows:
        for c, w in enumerate(twips[: len(row.cells)]):
            row.cells[c].width = w


def build(spec, out):
    font = spec.get("font", "Arial")
    size = spec.get("size", 12)
    header_fill = spec.get("header_fill", HEADER_FILL)
    label_fill = spec.get("label_fill", LABEL_FILL)
    title_color = spec.get("title_color", "1F3864")
    doc = Document()
    section = doc.sections[0]
    if spec.get("landscape"):
        section.orientation = WD_ORIENT.LANDSCAPE
        section.page_width, section.page_height = section.page_height, section.page_width
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(section, side, Cm(1.6))
    sectPr = section._sectPr
    sectPr.append(OxmlElement("w:bidi"))

    if spec.get("title"):
        p = doc.add_paragraph()
        rtl_paragraph(p, WD_ALIGN_PARAGRAPH.CENTER)
        styled_run(p, spec["title"], font, size + 6, bold=True, color=title_color)
    if spec.get("subtitle"):
        p = doc.add_paragraph()
        rtl_paragraph(p, WD_ALIGN_PARAGRAPH.CENTER)
        styled_run(p, spec["subtitle"], font, size + 1, color="595959")

    for block in spec.get("blocks", []):
        kind = block.get("type")
        if kind == "heading":
            p = doc.add_paragraph()
            rtl_paragraph(p)
            p.paragraph_format.space_before = Pt(8)
            styled_run(p, block["text"], font, size + 2, bold=True, color=block.get("color", title_color))
        elif kind == "paragraph":
            p = doc.add_paragraph()
            rtl_paragraph(p)
            styled_run(p, block["text"], font, size)
        elif kind in ("bullets", "numbered"):
            for i, item in enumerate(block.get("items", []), 1):
                p = doc.add_paragraph()
                rtl_paragraph(p)
                p.paragraph_format.right_indent = Cm(0.5)
                marker = f"{i}. " if kind == "numbered" else "• "
                styled_run(p, marker + str(item), font, size)
        elif kind == "info":
            cols = block.get("cols", 2)
            rows = block.get("rows", [])
            n_rows = -(-len(rows) // cols)
            table = doc.add_table(rows=n_rows, cols=cols * 2)
            rtl_table(table)
            for i, (label, value) in enumerate(rows):
                r, c = divmod(i, cols)
                lc, vc = table.cell(r, c * 2), table.cell(r, c * 2 + 1)
                fill_cell(lc, label, font, size, bold=True)
                shade(lc, block.get("label_fill", label_fill))
                fill_cell(vc, value, font, size)
            set_widths(table, block.get("widths"), section)
            doc.add_paragraph()
        elif kind == "table":
            header = block.get("header", [])
            rows = block.get("rows", [])
            table = doc.add_table(rows=1 + len(rows), cols=len(header))
            rtl_table(table)
            for c, h in enumerate(header):
                cell = table.cell(0, c)
                fill_cell(cell, h, font, size, bold=True)
                shade(cell, block.get("header_fill", header_fill))
            for r, row in enumerate(rows, 1):
                for c, value in enumerate(row[: len(header)]):
                    fill_cell(table.cell(r, c), value, font, size)
            set_widths(table, block.get("widths"), section)
            doc.add_paragraph()
        elif kind == "pagebreak":
            doc.add_page_break()
        elif kind == "signature":
            items = block.get("items", [])
            table = doc.add_table(rows=1, cols=len(items))
            rtl_table(table)
            tblPr = table._tbl.tblPr
            borders = OxmlElement("w:tblBorders")
            for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
                el = OxmlElement(f"w:{edge}")
                el.set(qn("w:val"), "nil")
                borders.append(el)
            tblPr.append(borders)
            for c, item in enumerate(items):
                fill_cell(table.cell(0, c), item, font, size)
        else:
            raise SystemExit(f"unknown block type: {kind}")

    doc.save(out)
    print(f"saved {out}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as fh:
        build(json.load(fh), sys.argv[2])
