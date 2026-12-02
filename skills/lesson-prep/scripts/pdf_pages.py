#!/usr/bin/env python3
"""Find and read the pages of a textbook PDF that belong to one lesson.

Arabic PDFs are awkward: text may come out in presentation forms, with
tatweel/diacritics, or not at all (scanned books). This script normalises
text before searching so "الدورة المائية" matches however the PDF stored it,
and can render pages to PNG so you can read scanned pages visually.

Usage:
  pdf_pages.py info   BOOK.pdf                 # page count + printed page number guess per page
  pdf_pages.py search BOOK.pdf "عنوان الدرس" [more terms...]
  pdf_pages.py text   BOOK.pdf 12-15           # PDF page indices (1-based), not printed numbers
  pdf_pages.py render BOOK.pdf 12-15 OUT_DIR   # PNGs for visual reading / scanned books
"""
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ARABIC_DIACRITICS = re.compile(r"[ؐ-ًؚ-ٰٟۖ-ۭـ]")
# direction marks/embeddings that pdftotext wraps Arabic in; they hide text from searches
BIDI_CONTROLS = re.compile("[‎‏‪-‮⁦-⁩؜]")
# presentation-form diacritics: NFKC turns these into " " + mark, splitting words
PRESENTATION_MARKS = re.compile("[ﹰ-ﹿ]")
AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


def normalise(text: str) -> str:
    text = BIDI_CONTROLS.sub("", text)
    text = PRESENTATION_MARKS.sub("", text)
    text = unicodedata.normalize("NFKC", text)  # presentation forms -> base letters
    text = ARABIC_DIACRITICS.sub("", text)
    text = re.sub("[إأآٱ]", "ا", text)
    text = text.replace("ى", "ي").replace("ة", "ه")
    text = text.translate(AR_DIGITS)
    # the lam-alef ligature is sometimes extracted in the wrong order ("استهالك");
    # fold both orders to one form so searches match either way
    text = text.replace("لا", "ال")
    return re.sub(r"\s+", " ", text).strip().lower()


def page_count(pdf: str) -> int:
    from pypdf import PdfReader
    return len(PdfReader(pdf).pages)


def page_text(pdf: str, page: int) -> str:
    """pdftotext keeps Arabic in logical order more reliably than most Python libs."""
    try:
        out = subprocess.run(
            ["pdftotext", "-f", str(page), "-l", str(page), "-layout", pdf, "-"],
            capture_output=True, text=True, timeout=60,
        )
        if out.returncode == 0 and out.stdout.strip():
            return BIDI_CONTROLS.sub("", out.stdout)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    from pypdf import PdfReader
    return BIDI_CONTROLS.sub("", PdfReader(pdf).pages[page - 1].extract_text() or "")


def parse_range(spec: str, total: int):
    pages = set()
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-", 1)
            pages.update(range(int(a), int(b) + 1))
        else:
            pages.add(int(part))
    return [p for p in sorted(pages) if 1 <= p <= total]


def printed_number(text: str):
    """Guess the number printed on the page (header/footer), which often differs from the PDF index."""
    lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
    for line in lines[-3:] + lines[:2]:
        m = re.fullmatch(r"[-–\s]*(\d{1,4})[-–\s]*", normalise(line))
        if m:
            return int(m.group(1))
    return None


def cmd_info(pdf):
    total = page_count(pdf)
    print(f"pages: {total}")
    print("Note: in extracted Arabic, a lam-alef (لا) may appear reversed as (ال), e.g. استهالك = استهلاك.")
    empty = 0
    for p in range(1, total + 1):
        t = page_text(pdf, p)
        chars = len(normalise(t))
        if chars < 20:
            empty += 1
        first = normalise(t)[:60]
        print(f"pdf p{p:>4} | printed {printed_number(t) or '-':>4} | {chars:>5} chars | {first}")
    if empty > total * 0.5:
        print("\nNOTE: most pages have no text layer -> scanned book. Use `render` and read the PNGs.")


def cmd_search(pdf, terms):
    total = page_count(pdf)
    wanted = [normalise(t) for t in terms]
    hits = []
    for p in range(1, total + 1):
        t = normalise(page_text(pdf, p))
        found = [w for w in wanted if w and w in t]
        if found:
            hits.append((p, found, t))
    if not hits:
        print("no matches. Try fewer/shorter words, or the book may be scanned (run `info`).")
    for p, found, t in hits:
        w = found[0]
        i = t.find(w)
        snippet = t[max(0, i - 60): i + len(w) + 60]
        print(f"pdf p{p}: {', '.join(found)}  …{snippet}…")


def cmd_text(pdf, spec):
    total = page_count(pdf)
    for p in parse_range(spec, total):
        print(f"\n===== pdf page {p} =====")
        print(page_text(pdf, p))


def cmd_render(pdf, spec, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    total = page_count(pdf)
    for p in parse_range(spec, total):
        prefix = out / f"page-{p:04d}"
        subprocess.run(["pdftoppm", "-f", str(p), "-l", str(p), "-r", "110", "-png", "-singlefile", pdf, str(prefix)], check=True)
        print(f"{prefix}.png")


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 1
    cmd, pdf = argv[1], argv[2]
    if cmd == "info":
        cmd_info(pdf)
    elif cmd == "search" and len(argv) >= 4:
        cmd_search(pdf, argv[3:])
    elif cmd == "text" and len(argv) >= 4:
        cmd_text(pdf, argv[3])
    elif cmd == "render" and len(argv) >= 5:
        cmd_render(pdf, argv[3], argv[4])
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
