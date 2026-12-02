#!/usr/bin/env python3
"""Inspect and fill a Word (.docx) lesson-plan template without breaking its layout.

  docx_template.py inspect TEMPLATE.docx
      Prints every paragraph and table cell with a stable id, e.g.
        P3            "عنوان الدرس: ..........."
        T0.r2.c1      (empty)            <- usually where an answer goes
      Merged cells are listed once. Header/footer paragraphs appear as H0.P1 / F0.P1.

  docx_template.py fill TEMPLATE.docx FILL.json OUT.docx
      FILL.json:
        {
          "cells":   { "T0.r2.c1": "نص", "T0.r3.c1": ["سطر 1", "سطر 2"] },
          "replace": { "...........": "الدورة المائية", "[اسم المعلم]": "أ. محمد" }
        }
      - "cells" keys may be any id printed by inspect (P#, T#.r#.c#, H#.P#, F#.P#).
        The cell/paragraph content is replaced; the first run's font, size, colour,
        alignment and paragraph style are kept. A list becomes one paragraph per line.
      - "replace" swaps placeholder text anywhere (body, tables, header, footer),
        each placeholder once per paragraph, keeping the formatting of the run it is in
        where possible.
      Arabic text gets right-to-left paragraph/run settings so it doesn't render reversed.
"""
import copy
import json
import re
import sys

from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ARABIC = re.compile(r"[؀-ۿ]")


# ---------- walking the document ----------

def iter_cells(table):
    seen = set()
    for r, row in enumerate(table.rows):
        for c, cell in enumerate(row.cells):
            key = id(cell._tc)
            if key in seen:
                continue
            seen.add(key)
            yield r, c, cell


def collect(doc):
    """Ordered dict id -> (kind, obj). kind is 'p' (paragraph) or 'cell'."""
    items = {}
    for i, p in enumerate(doc.paragraphs):
        items[f"P{i}"] = ("p", p)
    for t, table in enumerate(doc.tables):
        for r, c, cell in iter_cells(table):
            items[f"T{t}.r{r}.c{c}"] = ("cell", cell)
            for nt, nested in enumerate(cell.tables):
                for nr, nc, ncell in iter_cells(nested):
                    items[f"T{t}.r{r}.c{c}.T{nt}.r{nr}.c{nc}"] = ("cell", ncell)
    for s, section in enumerate(doc.sections):
        for prefix, part in (("H", section.header), ("F", section.footer)):
            if part.is_linked_to_previous and s > 0:
                continue
            for i, p in enumerate(part.paragraphs):
                items[f"{prefix}{s}.P{i}"] = ("p", p)
            for t, table in enumerate(part.tables):
                for r, c, cell in iter_cells(table):
                    items[f"{prefix}{s}.T{t}.r{r}.c{c}"] = ("cell", cell)
    return items


def text_of(kind, obj):
    if kind == "p":
        return obj.text
    return "\n".join(p.text for p in obj.paragraphs)


# ---------- RTL helpers ----------

def set_rtl_paragraph(p):
    pPr = p._p.get_or_add_pPr()
    if pPr.find(qn("w:bidi")) is None:
        pPr.insert(0, OxmlElement("w:bidi"))


def set_rtl_run(run):
    rPr = run._r.get_or_add_rPr()
    if rPr.find(qn("w:rtl")) is None:
        rPr.append(OxmlElement("w:rtl"))
    # Arabic uses the complex-script size/bold; mirror the Latin ones if only those are set.
    sz, szcs = rPr.find(qn("w:sz")), rPr.find(qn("w:szCs"))
    if sz is not None and szcs is None:
        el = OxmlElement("w:szCs")
        el.set(qn("w:val"), sz.get(qn("w:val")))
        rPr.append(el)
    # Mirror bold to complex-script bold, including an explicit "not bold" (w:val="0"),
    # otherwise Arabic text in a non-bold cell can come out bold.
    b = rPr.find(qn("w:b"))
    if b is not None and rPr.find(qn("w:bCs")) is None:
        bcs = OxmlElement("w:bCs")
        val = b.get(qn("w:val"))
        if val is not None:
            bcs.set(qn("w:val"), val)
        rPr.append(bcs)


def sync_table_grid(doc):
    """Make each table's column grid match its cells' own widths.

    Templates often have a grid (w:tblGrid) that disagrees with the cell widths
    (w:tcW). Word follows the cells, LibreOffice the grid, so the same file can
    fit one page in Word and spill onto two elsewhere. Aligning them keeps the
    layout the template author saw."""
    for table in doc.tables:
        grid = table._tbl.tblGrid
        cols = grid.findall(qn("w:gridCol")) if grid is not None else []
        if not cols:
            continue
        for row in table.rows:
            tcs = row._tr.findall(qn("w:tc"))
            widths = []
            for tc in tcs:
                tcPr = tc.find(qn("w:tcPr"))
                w = tcPr.find(qn("w:tcW")) if tcPr is not None else None
                span = tcPr.find(qn("w:gridSpan")) if tcPr is not None else None
                if w is None or w.get(qn("w:type")) not in (None, "dxa") or span is not None:
                    widths = None
                    break
                widths.append(w.get(qn("w:w")))
            if widths and len(widths) == len(cols) and all(x and x.isdigit() for x in widths):
                for col, w in zip(cols, widths):
                    col.set(qn("w:w"), w)
                break


# ---------- filling ----------

def write_paragraph(p, text):
    runs = p.runs
    template_rpr = copy.deepcopy(runs[0]._r.rPr) if runs and runs[0]._r.rPr is not None else None
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    run = p.add_run(text)
    if template_rpr is not None:
        run._r.insert(0, template_rpr)
    if ARABIC.search(text):
        set_rtl_paragraph(p)
        set_rtl_run(run)
    return p


def write_cell(cell, value):
    lines = value if isinstance(value, list) else str(value).split("\n")
    lines = [str(l) for l in lines] or [""]
    paragraphs = cell.paragraphs
    first = paragraphs[0]
    for extra in paragraphs[1:]:
        extra._p.getparent().remove(extra._p)
    write_paragraph(first, lines[0])
    anchor = first._p
    for line in lines[1:]:
        new_p = copy.deepcopy(first._p)
        anchor.addnext(new_p)
        anchor = new_p
        from docx.text.paragraph import Paragraph
        write_paragraph(Paragraph(new_p, first._parent), line)


def replace_in_paragraph(p, old, new):
    if old not in p.text:
        return False
    # Fast path: placeholder sits inside one run -> keep that run's formatting.
    for run in p.runs:
        if old in run.text:
            run.text = run.text.replace(old, new, 1)
            if ARABIC.search(new):
                set_rtl_paragraph(p)
                set_rtl_run(run)
            return True
    # Placeholder split across runs: rebuild the paragraph with the first run's formatting.
    write_paragraph(p, p.text.replace(old, new, 1))
    return True


def all_paragraphs(doc):
    for kind, obj in collect(doc).values():
        if kind == "p":
            yield obj
        else:
            yield from obj.paragraphs


def cmd_inspect(path):
    doc = Document(path)
    for key, (kind, obj) in collect(doc).items():
        t = text_of(kind, obj).strip()
        shown = json.dumps(t, ensure_ascii=False) if t else "(empty)"
        print(f"{key:<22} {shown}")


def cmd_fill(path, fill_path, out_path):
    doc = Document(path)
    with open(fill_path, encoding="utf-8") as fh:
        spec = json.load(fh)
    items = collect(doc)
    missing = []
    for key, value in (spec.get("cells") or {}).items():
        if key not in items:
            missing.append(key)
            continue
        kind, obj = items[key]
        if kind == "cell":
            write_cell(obj, value)
        else:
            write_paragraph(obj, "\n".join(value) if isinstance(value, list) else str(value))
    unused = []
    for old, new in (spec.get("replace") or {}).items():
        hit = False
        for p in all_paragraphs(doc):
            while old in p.text and replace_in_paragraph(p, old, str(new)):
                hit = True
                if old in str(new):
                    break
        if not hit:
            unused.append(old)
    sync_table_grid(doc)
    doc.save(out_path)
    print(f"saved {out_path}")
    if missing:
        print("WARNING unknown ids (run inspect again):", ", ".join(missing))
    if unused:
        print("WARNING placeholders not found:", ", ".join(unused))


if __name__ == "__main__":
    a = sys.argv
    if len(a) == 3 and a[1] == "inspect":
        cmd_inspect(a[2])
    elif len(a) == 5 and a[1] == "fill":
        cmd_fill(a[2], a[3], a[4])
    else:
        print(__doc__)
        sys.exit(1)
