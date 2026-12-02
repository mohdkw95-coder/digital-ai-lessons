---
name: lesson-prep
description: >-
  يحضّر الدرس لأي مادة من كتاب المادة وقالب التحضير: المعلم يعطي الكتاب (PDF أو صور أو Word)
  ويحدد الدرس أو الصفحات، ويعطي قالب التحضير بأي صيغة (Word أو Excel أو PDF أو صورة للقالب، أو بدون قالب)،
  ويطلع له التحضير معبّى بنفس صيغة القالب وشكله، مبني على محتوى الكتاب نفسه.
  Prepares a complete lesson plan for any school subject from the teacher's own
  textbook and their school's lesson-plan template, returning the filled template
  in its original format. Use this whenever a teacher asks to prepare, write or fill
  a lesson plan, e.g. "حضّر لي درس"، "تحضير درس"، "عبّ لي قالب التحضير"، "خطة درس"،
  "سوّ لي التحضير من الكتاب"، "تحضير يومي"، "lesson plan from this textbook", or
  attaches a textbook and a template together, even if they don't say "lesson plan"
  explicitly. Not for building quizzes or worksheets alone (unless as part of a plan),
  and not for weekly/yearly distribution plans (توزيع المنهج) unless asked.
---

# تحضير الدرس (Lesson prep)

A teacher hands you two things: the **book** and the **template**. They want back
the template, filled in, ready to print or upload, with content that really comes
from their book. That is the whole job. A beautiful plan in the wrong format, or a
correct format filled with generic content that isn't in their book, both fail them.

## What you need before starting

| Need | If missing |
|---|---|
| The textbook (PDF, images of pages, Word, PowerPoint) | Ask for it. Don't write from memory: curricula differ by country and edition. |
| Which lesson: a title, unit/lesson number, or pages | Ask. If they give a title only, find it in the book (step 1). |
| The template | Optional. Without one, use the default structure (references/pedagogy.md §7) and say so. |
| Grade, lesson duration, number of periods | Use what the book/template shows; otherwise default to 1 period × 45 min and say so. |
| Teacher name, school, date, class section | Leave those fields blank unless given. Teachers fill these per class. |

Ask everything missing in one short message, in the teacher's own dialect. Don't
ask about things you can find yourself in the files.

Scripts live in `scripts/` next to this file. Run them with `python3`; each prints
its usage with no arguments.

## Step 1: Find the lesson in the book

Goal: read exactly the lesson's pages, all of them, and nothing much else. Books are
long; reading the whole thing wastes time and pulls in content from other lessons.

PDF:
1. `pdf_pages.py search BOOK.pdf "<lesson title>"` (try 2-3 short key words if the
   full title fails; titles often wrap or differ slightly from the table of contents).
2. **Printed page numbers ≠ PDF page indices.** "ص 34" in the book is often PDF page
   40 because of covers and intro pages. `pdf_pages.py info BOOK.pdf` shows both;
   when the teacher gives page numbers, map them before reading.
3. `pdf_pages.py text BOOK.pdf <from>-<to>` to read the lesson. The lesson usually
   ends where the next lesson's title or the unit review starts; read one page past
   the end to be sure you didn't cut off its exercises.
4. If the text is empty or garbled (scanned book, or broken Arabic extraction),
   `pdf_pages.py render BOOK.pdf <range> <dir>` and read the PNGs. Also render pages
   with figures, tables or activity boxes you plan to reference, so you describe
   them correctly.

Extracted Arabic text is good enough to understand the lesson but not to copy
numbers from: lesson codes ("3-2" may come out "2-3"), fractions, equations, page
references and mixed Arabic/Latin lines can be reordered, and a word can be split
by a stray space. Before copying any number, formula, example or exercise into the
plan, check it against the rendered page image. For maths and science lessons,
render the lesson pages as a matter of course.

Images of pages: read them directly. Word/PowerPoint: extract the text (python-docx /
python-pptx) and look for the lesson.

From the pages, note: the lesson title exactly as printed, unit name, the book's own
objectives/outcomes box if any, key terms, figures and activities with their page
numbers, review questions, and any Quran/Hadith/quotes (to be copied verbatim).

## Step 2: Understand the template

Figure out every field the template expects, where its answer goes, and how much
room it has. Pick the path by format:

| Template | How to inspect | How to fill |
|---|---|---|
| Word `.docx` | `docx_template.py inspect T.docx` | `docx_template.py fill T.docx fill.json out.docx` |
| Word `.doc` (old) | convert first: `soffice --headless --convert-to docx T.doc` | then as .docx |
| Excel `.xlsx` | `xlsx_template.py inspect T.xlsx` | `xlsx_template.py fill T.xlsx fill.json out.xlsx` |
| PDF with form fields | `pdf_form.py inspect T.pdf` | `pdf_form.py fill T.pdf fill.json out.pdf`, then check the Arabic renders (step 4) |
| PDF without fields, image, photo of a printed form | render/look at it | Rebuild it as Word with `build_docx.py`, copying its headings, table columns and order, and deliver `.docx` (plus a `.pdf` export if they gave a PDF). Explain in one line why it's Word. |
| No template | n/a | `build_docx.py` with the default structure in references/pedagogy.md §7 |

Reading the inspect output:
- A label cell (e.g. "الأهداف") usually has its answer in the next cell **to the
  left** in RTL tables (the higher column index in the inspect ids once the table is
  bidi; check by looking at which neighbour is empty), or in the row below.
- Dotted lines (……, .....), underscores, `[ ]` or `{ }` placeholders inside a
  paragraph are filled with the `replace` map, not by overwriting the paragraph,
  so the label text survives.
- Example text that ships with the template (e.g. "اكتب الهدف هنا") should be replaced.
- If a field's meaning is unclear, check references/pedagogy.md §6. If still
  unclear, fill your best reading and mention it in the summary rather than
  stopping the whole job.

Respect the room each field has. A one-line cell gets a short phrase; a large box
gets a list. Overflowing text that pushes the table to a second page is a common way
plans look broken.

## Step 3: Write the content

Read references/pedagogy.md before drafting: it covers objectives, timing,
assessment, differentiation, language, and what each common label means.

The rules that matter most:
- **Grounded in the book.** Concepts, examples, activities and questions come from
  the pages you read, cited with page numbers where useful ("نشاط ص 34"). Add your
  own teaching ideas freely, but no facts that contradict the book and no content from
  other lessons.
- **Measurable objectives**, timed phases that add up exactly to the duration, and
  real assessment questions written out in full.
- **Write in الفصحى** (official document), whatever dialect the teacher used, except
  foreign-language subjects (see pedagogy.md §5).
- **Never invent official codes** (curriculum standards, competency numbers). Copy
  them if supplied, otherwise leave the code blank and say so.
- **Don't touch** date, teacher name, signatures, reflection/notes fields unless
  given the content.

Then write the fill file (JSON) for the chosen script, mapping each field id to its
text. Use lists for multi-line answers.

## Step 4: Fill and check

1. Run the fill/build script.
2. Check the result like the teacher will see it:
   `bash scripts/render_preview.sh out.docx preview/` and look at the PNGs. Check:
   Arabic reads right-to-left and letters are joined; nothing overflows or spills
   onto an unexpected page; no field that should be filled is empty; no leftover
   placeholder (……, [ ], "اكتب هنا"); labels are intact.
   If soffice isn't available, re-run `inspect` on the output and read it instead.
3. Fix and re-run until it's clean. Two quick iterations beat one hand-over with a
   broken table.

Name the output after the lesson, e.g. `تحضير - الدورة المائية.docx`, in the same
format as the template (except the flat-PDF/image case above).

## Step 5: Hand over

Give the file, then a short summary in the teacher's dialect:
- the lesson and the book pages you used (printed numbers),
- any assumption (duration, grade, a field you interpreted),
- fields left blank on purpose (date, name, codes not supplied),
- one line offering the obvious next step (e.g. a worksheet for the lesson, or the
  next lesson in the same template).

Keep it short. The plan is the deliverable, not the message.

## Several lessons at once

If asked for several lessons (e.g. a whole unit), do step 2 once, then repeat steps
1, 3 and 4 per lesson and deliver one file per lesson unless they want them combined.
Keep the style consistent across lessons.
