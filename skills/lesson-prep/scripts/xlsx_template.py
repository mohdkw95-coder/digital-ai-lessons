#!/usr/bin/env python3
"""Inspect and fill an Excel (.xlsx) lesson-plan template, keeping its styles.

  xlsx_template.py inspect TEMPLATE.xlsx
      Per sheet: direction (RTL/LTR), merged ranges, and every cell in the used
      range that has text, plus empty cells that sit next to a label (likely answers).

  xlsx_template.py fill TEMPLATE.xlsx FILL.json OUT.xlsx
      FILL.json: { "Sheet1!C4": "نص", "Sheet1!C5": ["سطر 1", "سطر 2"] }
      A list is joined with line breaks. Writing into a merged range writes the
      top-left cell. Wrap text is switched on so long text stays inside the cell,
      and the row is made taller when the text needs more lines. Each sheet is set
      to print one page wide (as many pages tall as needed).
"""
import json
import sys

from openpyxl import load_workbook
from openpyxl.styles import Alignment
from openpyxl.utils import get_column_letter, range_boundaries


def merged_anchor(ws, coord):
    for rng in ws.merged_cells.ranges:
        if coord in rng:
            return rng.start_cell.coordinate, rng
    return coord, None


def cmd_inspect(path):
    wb = load_workbook(path)
    for ws in wb.worksheets:
        rtl = bool(ws.sheet_view.rightToLeft)
        print(f"\n=== sheet '{ws.title}'  dims={ws.dimensions}  direction={'RTL' if rtl else 'LTR'}")
        if ws.merged_cells.ranges:
            print("merged:", ", ".join(str(r) for r in ws.merged_cells.ranges))
        merged_inner = set()
        for rng in ws.merged_cells.ranges:
            for row in ws.iter_rows(min_row=rng.min_row, max_row=rng.max_row, min_col=rng.min_col, max_col=rng.max_col):
                for c in row:
                    merged_inner.add(c.coordinate)
            # keep anchor visible
            merged_inner.discard(rng.start_cell.coordinate)
        for row in ws.iter_rows():
            for cell in row:
                if cell.coordinate in merged_inner:
                    continue
                v = cell.value
                if v not in (None, ""):
                    print(f"{ws.title}!{cell.coordinate:<7} {json.dumps(str(v), ensure_ascii=False)}")
                else:
                    # empty cell beside a label: print as a candidate answer slot
                    neighbours = []
                    for dr, dc in ((0, -1), (0, 1), (-1, 0)):
                        r, c = cell.row + dr, cell.column + dc
                        if r >= 1 and c >= 1:
                            nv = ws.cell(r, c).value
                            if isinstance(nv, str) and nv.strip():
                                neighbours.append(nv.strip()[:30])
                    if neighbours:
                        print(f"{ws.title}!{cell.coordinate:<7} (empty, next to: {' | '.join(neighbours)})")


def cmd_fill(path, fill_path, out_path):
    wb = load_workbook(path)
    with open(fill_path, encoding="utf-8") as fh:
        spec = json.load(fh)
    for ref, value in spec.items():
        sheet, coord = ref.split("!", 1) if "!" in ref else (wb.active.title, ref)
        ws = wb[sheet]
        anchor, rng = merged_anchor(ws, coord)
        text = "\n".join(map(str, value)) if isinstance(value, list) else value
        cell = ws[anchor]
        cell.value = text
        al = cell.alignment
        cell.alignment = Alignment(
            horizontal=al.horizontal or ("right" if ws.sheet_view.rightToLeft else None),
            vertical=al.vertical or "top",
            wrap_text=True,
            readingOrder=2 if isinstance(text, str) and any("؀" <= ch <= "ۿ" for ch in text) else al.readingOrder,
        )
        if isinstance(text, str):
            # estimate needed height: chars per line from column width, ~15pt per line
            if rng is not None:
                min_col, min_row, max_col, max_row = range_boundaries(str(rng))
            else:
                min_col = max_col = cell.column
                min_row = max_row = cell.row
            width = sum((ws.column_dimensions[get_column_letter(c)].width or 10) for c in range(min_col, max_col + 1))
            per_line = max(8, int(width * 1.3))  # Arabic averages a bit narrower than Latin
            lines = sum(max(1, -(-len(part) // per_line)) for part in text.split("\n"))
            rows = max_row - min_row + 1
            needed = lines * 15 / rows
            for r in range(min_row, max_row + 1):
                cur = ws.row_dimensions[r].height or 15
                if needed > cur:
                    ws.row_dimensions[r].height = needed
    # Filled cells grow taller; make sure the sheet still prints one page wide.
    for ws in wb.worksheets:
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.save(out_path)
    print(f"saved {out_path}")


if __name__ == "__main__":
    a = sys.argv
    if len(a) == 3 and a[1] == "inspect":
        cmd_inspect(a[2])
    elif len(a) == 5 and a[1] == "fill":
        cmd_fill(a[2], a[3], a[4])
    else:
        print(__doc__)
        sys.exit(1)
