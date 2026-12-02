/* صفحة عرض الدرس: الخطة + الطباعة + الاختبار القصير. */
(function () {
  const { renderLessonPlan } = window.LessonRender;
  const { renderQuiz, gradeQuiz, resetQuiz } = window.LessonQuiz;
  const store = window.LessonStore;

  const id = new URLSearchParams(location.search).get("id");
  const lesson = id ? store.getLessonById(id) : null;
  const planEl = document.getElementById("plan");
  const actionsEl = document.getElementById("actions");

  if (!lesson) {
    planEl.innerHTML = '<p class="empty">الدرس غير موجود. <a href="index.html">ارجع للمكتبة</a></p>';
    return;
  }

  document.title = lesson.title + " · دروس الذكاء الرقمي";
  planEl.innerHTML = renderLessonPlan(lesson);

  actionsEl.innerHTML = `
    <a class="btn" href="index.html">→ المكتبة</a>
    <button type="button" class="btn" id="print">طباعة / PDF</button>
    <button type="button" class="btn" id="student-mode" aria-pressed="false">وضع الطلاب (الاختبار بس)</button>
    <a class="btn" href="planner.html?${lesson.custom ? "edit" : "copy"}=${encodeURIComponent(lesson.id)}">
      ${lesson.custom ? "تعديل" : "نسخة للتعديل"}
    </a>
    ${lesson.custom ? '<button type="button" class="btn danger" id="delete">حذف</button>' : ""}
  `;

  document.getElementById("print").addEventListener("click", () => window.print());

  // وضع الطلاب: يخفي خطة الدرس (وفيها الإجابات) ويخلي الاختبار بس للعرض على الشاشة
  const studentBtn = document.getElementById("student-mode");
  studentBtn.addEventListener("click", () => {
    const on = document.body.classList.toggle("student-mode");
    studentBtn.setAttribute("aria-pressed", String(on));
    studentBtn.textContent = on ? "رجوع لخطة الدرس" : "وضع الطلاب (الاختبار بس)";
    window.scrollTo(0, 0);
  });

  const del = document.getElementById("delete");
  if (del) {
    del.addEventListener("click", () => {
      if (confirm(`حذف "${lesson.title}"؟ ما تقدر ترجعه.`)) {
        store.deleteLesson(lesson.id);
        location.href = "index.html";
      }
    });
  }

  const questions = (lesson.assessment || []).filter((q) => q.question && (q.options || []).length);
  studentBtn.hidden = !questions.length;
  if (questions.length) {
    const quizEl = document.getElementById("quiz");
    const scoreEl = document.getElementById("score");
    document.getElementById("quiz-section").hidden = false;
    renderQuiz(quizEl, questions);

    document.getElementById("check").addEventListener("click", () => {
      const { correct, total } = gradeQuiz(quizEl, questions);
      scoreEl.textContent = `النتيجة: ${correct} من ${total}`;
    });
    document.getElementById("reset").addEventListener("click", () => {
      resetQuiz(quizEl);
      scoreEl.textContent = "";
    });
  }
})();
