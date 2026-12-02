#!/usr/bin/env bash
# Render a .docx / .xlsx / .pdf to PNG page images so you can look at the result
# before handing it over (Arabic direction, overflowing cells, empty fields).
#   render_preview.sh FILE OUT_DIR
# Prints the PNG paths. Needs LibreOffice (soffice) for Office files and pdftoppm.
set -euo pipefail
file="$1"; out="${2:-preview}"
mkdir -p "$out"
case "${file,,}" in
  *.pdf) pdf="$file" ;;
  *)
    if ! command -v soffice >/dev/null 2>&1; then
      echo "soffice not installed: can't render $file; inspect it with the *_template.py inspect command instead" >&2
      exit 2
    fi
    soffice --headless --convert-to pdf --outdir "$out" "$file" >/dev/null 2>&1
    pdf="$out/$(basename "${file%.*}").pdf"
    ;;
esac
pdftoppm -r 80 -png "$pdf" "$out/page"
ls "$out"/page*.png
