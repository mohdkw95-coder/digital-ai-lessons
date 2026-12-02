# Writing the lesson content

Read this when drafting what goes into the plan. The template decides the
*sections*; this file is about making each section good.

## Contents
1. Objectives
2. Lesson flow and timing
3. Assessment
4. Differentiation
5. Language and tone
6. Common template labels and what they mean
7. Default structure (no template)

## 1. Objectives (الأهداف / نواتج التعلم / الكفايات الخاصة)

- Measurable, one behaviour each, starting with an observable verb:
  يذكر، يعدّد، يعرّف، يميّز، يقارن، يصنّف، يفسّر، يستنتج، يحلّ، يطبّق، يرسم، يصمّم، يقيّم، يبدي رأيه.
  Avoid "يفهم" / "يعرف" / "يتعرّف على" on their own: they can't be observed.
- Spread across levels (remember → understand → apply → analyse/create). Three to
  five objectives fit a 45-minute lesson; more than six can't all be reached.
- Every objective must be reachable from the pages given. If the book's lesson
  lists its own objectives or outcomes (often a box at the start), use those
  wording-first and only rephrase to make them measurable.
- Kuwait's competency-based curriculum (المنهج الوطني الكويتي) uses
  الكفاية العامة → الكفاية الخاصة → معايير المنهج. If the template asks for these
  and the book or teacher supplies the codes/wording, copy them exactly. If they
  don't, write the competency in words and leave the code blank for the teacher
  (say so in the summary). Never invent standard codes such as "1-2-3": a wrong
  code on an official plan is worse than an empty one.

## 2. Lesson flow and timing (سير الدرس / الإجراءات / خطة السير)

Typical phases (use the template's names if it has its own):

| Phase | Share of time | What it does |
|---|---|---|
| التهيئة / التمهيد | ~10% | Hooks attention, links to prior knowledge (a question, picture, short story, quick demo) |
| العرض / الشرح / الأنشطة | ~60% | New content through activities; students do, not just listen |
| التطبيق / الممارسة | ~15% | Students use the idea themselves (worksheet, book exercise, pair task) |
| التقويم الختامي / الغلق | ~15% | Checks the objectives and sums up |

- Minutes must add up to the lesson duration exactly (default 45 if nobody says).
- For each activity say what the teacher does *and* what students do. Templates
  often have separate columns (دور المعلم / دور المتعلم); fill both.
- Use the book: name the actual figure, activity box, experiment or exercise with its
  page number ("نشاط ص 34", "الشكل 3-2"). This is what makes the plan usable
  tomorrow morning instead of generic.
- Use materials a normal classroom has (board, projector, book, worksheet,
  simple lab kit). Ask before assuming a lab or devices.

## 3. Assessment (التقويم)

- Each objective gets at least one check. Mix formats: oral questions during the
  lesson (تقويم تكويني), an exit ticket or short quiz at the end (تقويم ختامي).
- Write the actual questions, not "يسأل المعلم أسئلة". Include the expected
  answer for closed questions when the template has room, or in an answer key
  at the end if the teacher asked for one.
- Prefer the book's own review questions where they fit, citing the page.

## 4. Differentiation (مراعاة الفروق الفردية / التمايز)

- Support (للطلاب ذوي صعوبات التعلم / الدعم): concrete aids: pictures, a partly
  completed table, fewer steps, peer help.
- Enrichment (للمتميزين / الإثراء): a harder application, a research question, a
  creative product.
- Keep each to one or two practical sentences.

## 5. Language and tone

- Write the plan in Modern Standard Arabic (الفصحى): it is an official document,
  even if the teacher talked to you in Kuwaiti dialect.
- Exception: language subjects. English/French lessons: write objectives and
  in-class language in that language if the template is in that language, or if
  the teacher's school does so; ask if unclear. Arabic grammar lessons: keep
  examples fully voweled where it matters (إعراب).
- Religion (التربية الإسلامية): quote Quran and Hadith exactly as they appear in
  the book; do not quote from memory, and keep the book's references.
- Short, concrete sentences. A teacher reads this standing in front of a class.
- Teacher's voice is third person present (يعرض المعلم…، يناقش الطلاب…) unless
  the template's examples use first person.

## 6. Common template labels

| Label (any of) | Put here |
|---|---|
| المادة / المبحث | subject |
| الصف / المرحلة / الشعبة / الفصل | grade, section (leave الشعبة blank if unknown) |
| الوحدة / المجال / المحور | unit name from the book |
| عنوان الدرس / الموضوع | lesson title as printed in the book |
| رقم الحصة / عدد الحصص / الزمن | period info; default 1 × 45 min |
| التاريخ / اليوم | leave blank unless given: teachers fill these per class |
| الكفاية العامة / الخاصة / معايير المنهج | see §1 |
| الأهداف السلوكية / نواتج التعلم | objectives §1 |
| المفاهيم / المصطلحات / المفردات | key terms from the lesson |
| الخبرات السابقة / المتطلبات القبلية | what students learned before that this builds on |
| الوسائل / مصادر التعلم / الأدوات | materials; include "الكتاب المدرسي ص ..." |
| استراتيجيات التدريس / طرق التدريس | named strategies: التعلم التعاوني، العصف الذهني، الاستقصاء، فكّر-زاوج-شارك، لعب الأدوار، التعلم باللعب… |
| التهيئة / العرض / التطبيق / الغلق | flow §2 |
| التقويم / أساليب التقويم | §3 |
| الواجب / النشاط البيتي | short homework tied to the objectives, with book page if from the book |
| ملاحظات / التأمل الذاتي | leave blank: written after teaching |
| اسم المعلم / توقيع رئيس القسم / الموجه | leave blank unless the teacher gave their name |

Leaving a field blank on purpose is fine. Filling it with something invented is not.

## 7. Default structure (no template)

When the teacher has no template, build one with `build_docx.py` in this order:

1. Title: "تحضير درس: <عنوان الدرس>"; subtitle: المادة – الصف
2. info grid: المادة، الصف، الوحدة، عنوان الدرس، عدد الحصص، الزمن، الصفحات، التاريخ (blank)
3. الأهداف (numbered)
4. المفاهيم والمفردات (bullets)
5. الخبرات السابقة (paragraph)
6. الوسائل ومصادر التعلم (bullets)
7. استراتيجيات التدريس (bullets)
8. سير الدرس: table with columns المرحلة | الزمن | دور المعلم | دور المتعلم
9. التقويم (numbered questions; answers in brackets)
10. مراعاة الفروق الفردية: info grid with الدعم / الإثراء
11. الواجب
12. signature row: المعلم ........ | رئيس القسم ........
