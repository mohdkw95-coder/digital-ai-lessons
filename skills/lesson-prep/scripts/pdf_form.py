#!/usr/bin/env python3
"""Fill a PDF template that has real form fields (AcroForm).

  pdf_form.py inspect TEMPLATE.pdf
      Lists the fillable fields (name, type, current value). If it prints
      "no form fields", the PDF is a flat page: rebuild it as Word instead
      (see SKILL.md, "PDF without fields").

  pdf_form.py fill TEMPLATE.pdf FILL.json OUT.pdf
      FILL.json: { "field_name": "نص", ... }

Arabic in PDF form fields often renders as disconnected or reversed letters,
because the viewer draws the field itself. Always render the result
(render_preview.sh) and look at it; if the Arabic is broken, fall back to
rebuilding the template as Word.
"""
import json
import sys

from pypdf import PdfReader, PdfWriter


def cmd_inspect(path):
    reader = PdfReader(path)
    fields = reader.get_fields() or {}
    if not fields:
        print("no form fields")
        return
    for name, f in fields.items():
        print(f"{name!r:<40} type={f.get('/FT')} value={f.get('/V')!r}")


def cmd_fill(path, fill_path, out_path):
    reader = PdfReader(path)
    writer = PdfWriter()
    writer.append(reader)
    with open(fill_path, encoding="utf-8") as fh:
        values = {k: ("\n".join(v) if isinstance(v, list) else str(v)) for k, v in json.load(fh).items()}
    for page in writer.pages:
        writer.update_page_form_field_values(page, values, auto_regenerate=False)
    writer.set_need_appearances_writer(True)
    with open(out_path, "wb") as fh:
        writer.write(fh)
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
