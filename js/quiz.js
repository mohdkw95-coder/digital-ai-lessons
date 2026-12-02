/* اختبار تفاعلي مبني على أسئلة "التقويم" في الدرس. */
(function () {
  const { escapeHtml } = window.LessonRender;

  function renderQuiz(container, questions) {
    container.innerHTML = questions
      .map(
        (q, qi) => `<fieldset class="q" data-q="${qi}">
          <legend>${qi + 1}. ${escapeHtml(q.question)}</legend>
          ${(q.options || [])
            .map(
              (o, oi) => `<label class="opt"><input type="radio" name="q${qi}" value="${oi}"> <span>${escapeHtml(o)}</span></label>`
            )
            .join("")}
        </fieldset>`
      )
      .join("");
  }

  function gradeQuiz(container, questions) {
    let correct = 0;
    questions.forEach((q, qi) => {
      const fs = container.querySelector(`[data-q="${qi}"]`);
      const chosen = fs.querySelector("input:checked");
      fs.querySelectorAll(".opt").forEach((label, oi) => {
        label.classList.toggle("right", oi === Number(q.answer));
        label.classList.toggle("wrong", !!chosen && Number(chosen.value) === oi && oi !== Number(q.answer));
      });
      if (chosen && Number(chosen.value) === Number(q.answer)) correct++;
    });
    return { correct, total: questions.length };
  }

  function resetQuiz(container) {
    container.querySelectorAll("input").forEach((i) => (i.checked = false));
    container.querySelectorAll(".opt").forEach((l) => l.classList.remove("right", "wrong"));
  }

  window.LessonQuiz = { renderQuiz, gradeQuiz, resetQuiz };
})();
