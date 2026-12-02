/* صفحة تحضير الدرس: نموذج + معاينة مباشرة + حفظ وتصدير واستيراد. */
(function () {
  const store = window.LessonStore;
  const { renderLessonPlan } = window.LessonRender;

  const form = document.getElementById("form");
  const previewEl = document.getElementById("preview");
  const statusEl = document.getElementById("status");
  const activitiesEl = document.getElementById("activities");
  const questionsEl = document.getElementById("questions");
  const activityTpl = document.getElementById("activity-tpl");
  const questionTpl = document.getElementById("question-tpl");

  const params = new URLSearchParams(location.search);
  const editId = params.get("edit");
  const copyId = params.get("copy");
  let currentId = editId || store.newLessonId();
  let questionCounter = 0;

  function lines(text) {
    return String(text || "").split("\n").map((s) => s.trim()).filter(Boolean);
  }

  function addActivity(data) {
    const node = activityTpl.content.firstElementChild.cloneNode(true);
    if (data) {
      node.querySelector('[data-field="title"]').value = data.title || "";
      node.querySelector('[data-field="minutes"]').value = data.minutes ?? 10;
      node.querySelector('[data-field="description"]').value = data.description || "";
    }
    activitiesEl.appendChild(node);
  }

  function addQuestion(data) {
    const node = questionTpl.content.firstElementChild.cloneNode(true);
    const group = "answer-" + questionCounter++;
    node.querySelectorAll("[data-answer]").forEach((r) => (r.name = group));
    if (data) {
      node.querySelector('[data-field="question"]').value = data.question || "";
      node.querySelectorAll("[data-option]").forEach((input, i) => (input.value = (data.options || [])[i] || ""));
      const correct = node.querySelector(`[data-answer][value="${Number(data.answer) || 0}"]`);
      if (correct) correct.checked = true;
    } else {
      node.querySelector("[data-answer]").checked = true;
    }
    questionsEl.appendChild(node);
  }

  function readActivities() {
    return [...activitiesEl.children].map((item) => ({
      title: item.querySelector('[data-field="title"]').value.trim(),
      minutes: Number(item.querySelector('[data-field="minutes"]').value) || 0,
      description: item.querySelector('[data-field="description"]').value.trim()
    })).filter((a) => a.title || a.description);
  }

  function readQuestions() {
    return [...questionsEl.children].map((item) => {
      const inputs = [...item.querySelectorAll("[data-option]")];
      const checked = item.querySelector("[data-answer]:checked");
      const answerIndex = checked ? Number(checked.value) : 0;
      // نشيل الخيارات الفاضية ونعدّل رقم الإجابة الصحيحة على حسبها
      const kept = inputs.map((inp, i) => ({ text: inp.value.trim(), i })).filter((o) => o.text);
      return {
        question: item.querySelector('[data-field="question"]').value.trim(),
        options: kept.map((o) => o.text),
        answer: Math.max(0, kept.findIndex((o) => o.i === answerIndex))
      };
    }).filter((q) => q.question && q.options.length >= 2);
  }

  function readForm() {
    const f = form.elements;
    return {
      id: currentId,
      title: f.title.value.trim(),
      unit: f.unit.value.trim(),
      grade: f.grade.value.trim(),
      duration: Number(f.duration.value) || 45,
      objectives: lines(f.objectives.value),
      vocabulary: lines(f.vocabulary.value),
      resources: lines(f.resources.value),
      warmup: f.warmup.value.trim(),
      activities: readActivities(),
      assessment: readQuestions(),
      homework: f.homework.value.trim(),
      differentiation: { support: f.support.value.trim(), enrichment: f.enrichment.value.trim() },
      updatedAt: new Date().toISOString()
    };
  }

  function fillForm(lesson) {
    const f = form.elements;
    f.title.value = lesson.title || "";
    f.unit.value = lesson.unit || "";
    f.grade.value = lesson.grade || "";
    f.duration.value = lesson.duration || 45;
    f.objectives.value = (lesson.objectives || []).join("\n");
    f.vocabulary.value = (lesson.vocabulary || []).join("\n");
    f.resources.value = (lesson.resources || []).join("\n");
    f.warmup.value = lesson.warmup || "";
    f.homework.value = lesson.homework || "";
    f.support.value = (lesson.differentiation || {}).support || "";
    f.enrichment.value = (lesson.differentiation || {}).enrichment || "";
    activitiesEl.innerHTML = "";
    questionsEl.innerHTML = "";
    (lesson.activities || []).forEach(addActivity);
    (lesson.assessment || []).forEach(addQuestion);
  }

  function updatePreview() {
    previewEl.innerHTML = renderLessonPlan(readForm());
  }

  function setStatus(text) {
    statusEl.textContent = text;
  }

  function fillUnitSuggestions() {
    const units = [...new Set(store.getAllLessons().map((l) => l.unit).filter(Boolean))];
    document.getElementById("units").innerHTML = units.map((u) => `<option value="${u.replace(/"/g, "&quot;")}">`).join("");
  }

  function downloadJson(filename, data) {
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }

  // ---- الأحداث ----
  form.addEventListener("input", updatePreview);
  form.addEventListener("change", updatePreview);

  form.addEventListener("click", (e) => {
    const remove = e.target.closest("[data-remove]");
    if (remove) {
      remove.closest(".repeat-item").remove();
      updatePreview();
    }
  });

  document.getElementById("add-activity").addEventListener("click", () => { addActivity(); updatePreview(); });
  document.getElementById("add-question").addEventListener("click", () => { addQuestion(); updatePreview(); });

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const lesson = readForm();
    if (!lesson.title) return setStatus("اكتب عنوان الدرس أول.");
    if (store.saveLesson(lesson)) {
      location.href = "lesson.html?id=" + encodeURIComponent(lesson.id);
    } else {
      setStatus("ما قدرت أحفظ في هالمتصفح. جرّب تصدير الدرس كملف.");
    }
  });

  document.getElementById("export").addEventListener("click", () => {
    const list = store.readCustomLessons();
    if (!list.length) return setStatus("ما عندك دروس محفوظة للتصدير.");
    downloadJson("دروسي-الذكاء-الرقمي.json", list);
    setStatus(`تم تصدير ${list.length} درس.`);
  });

  document.getElementById("import").addEventListener("change", async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    try {
      const data = JSON.parse(await file.text());
      const incoming = (Array.isArray(data) ? data : [data]).filter((l) => l && l.id && l.title);
      incoming.forEach((l) => store.saveLesson(l));
      setStatus(`تم استيراد ${incoming.length} درس.`);
      fillUnitSuggestions();
    } catch (err) {
      setStatus("الملف مو بصيغة صحيحة.");
    }
    e.target.value = "";
  });

  // ---- البداية ----
  const source = store.getLessonById(editId || copyId || "");
  if (source) {
    fillForm(source);
    if (copyId) {
      form.elements.title.value = source.title + " (نسختي)";
      document.getElementById("form-title").textContent = "تعديل نسخة من درس جاهز";
    } else {
      document.getElementById("form-title").textContent = "تعديل الدرس";
    }
  } else {
    addActivity({ title: "", minutes: 10, description: "" });
    addQuestion();
  }

  fillUnitSuggestions();
  updatePreview();
})();
